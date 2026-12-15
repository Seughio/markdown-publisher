local dir = pandoc.path.directory(PANDOC_SCRIPT_FILE)
local dds_src = pandoc.path.join({dir, "..", "..", "..", "M3", "design-system", "src"})
local common = dofile(pandoc.path.join({dds_src, "common.lua"}))
local refs = dofile(pandoc.path.join({dds_src, "references.lua"}))
local literal, raw, markup, anchor, tuple = common.literal, common.raw, common.markup, common.anchor, common.tuple

local function trim(s)
  return (s:gsub("^%s+", ""):gsub("%s+$", ""))
end

local function meta_str(val)
  if val == nil then return nil end
  local s = trim(pandoc.utils.stringify(val))
  return s ~= "" and s or nil
end

local function plain_lit(val)
  local s = meta_str(val)
  return s and common.plain(literal(s)) or nil
end

local function meta_markup(val)
  if val == nil then return nil end
  local t = pandoc.utils.type(val)
  if t == "Blocks" then
    if #val == 0 then return nil end
    return markup(val)
  elseif t == "Inlines" then
    if #val == 0 then return nil end
    return markup({pandoc.Plain(val)})
  else
    local s = meta_str(val)
    if not s then return nil end
    return "[" .. s .. "]"
  end
end

local function meta_list_strings(val)
  if val == nil then return {} end
  local items = {}
  local t = pandoc.utils.type(val)
  if t == "List" then
    for _, entry in ipairs(val) do
      local s = meta_str(entry)
      if s then items[#items + 1] = s end
    end
  else
    local s = meta_str(val)
    if s then
      if s:find("[;；]") then
        for part in s:gmatch("[^;；]+") do
          local p = trim(part)
          if p ~= "" then items[#items + 1] = p end
        end
      else
        items[1] = s
      end
    end
  end
  return items
end

local function parse_authors(meta)
  local raw_authors = meta.author or meta.authors
  if raw_authors == nil then return "()", "()" end
  local entries, names = {}, {}
  local list = pandoc.utils.type(raw_authors) == "List" and raw_authors or {raw_authors}
  for _, item in ipairs(list) do
    if type(item) == "table" and item.name then
      local name_s = meta_str(item.name) or ""
      if name_s ~= "" then names[#names + 1] = literal(name_s) end
      local aff_parts = {}
      if item.affiliation then
        if pandoc.utils.type(item.affiliation) == "List" then
          for _, a in ipairs(item.affiliation) do
            local s = meta_str(a)
            if s then aff_parts[#aff_parts + 1] = s end
          end
        else
          local s = meta_str(item.affiliation)
          if s then aff_parts[#aff_parts + 1] = s end
        end
      end
      local corr = (item.corresponding == true or meta_str(item.corresponding) == "true")
      local email_s = meta_str(item.email)
      local orcid_s = meta_str(item.orcid)
      entries[#entries + 1] = "("
        .. "name: " .. literal(name_s)
        .. ", aff: " .. literal(table.concat(aff_parts, ","))
        .. ", corresponding: " .. tostring(corr)
        .. ", email: " .. (email_s and literal(email_s) or "none")
        .. ", orcid: " .. (orcid_s and literal(orcid_s) or "none")
        .. ")"
    else
      local name_s = meta_str(item)
      if name_s then
        names[#names + 1] = literal(name_s)
        entries[#entries + 1] = "(name: " .. literal(name_s)
          .. ", aff: \"\", corresponding: false, email: none, orcid: none)"
      end
    end
  end
  return tuple(entries), tuple(names)
end

local function parse_affiliations(meta)
  local raw_aff = meta.affiliations or meta.affiliation
  if raw_aff == nil then return "()" end
  local list = pandoc.utils.type(raw_aff) == "List" and raw_aff or {raw_aff}
  local entries = {}
  for idx, item in ipairs(list) do
    if type(item) == "table" and (item.name or item.text) then
      local id_s = meta_str(item.id) or tostring(idx)
      local body_s = meta_markup(item.name or item.text) or "[]"
      entries[#entries + 1] = "(id: " .. literal(id_s) .. ", name: " .. body_s .. ")"
    else
      local body_s = meta_markup(item)
      if body_s then
        entries[#entries + 1] = "(id: " .. literal(tostring(idx)) .. ", name: " .. body_s .. ")"
      end
    end
  end
  return tuple(entries)
end

local function parse_key_points(meta)
  local kp = meta["key-points"] or meta.highlights
  if kp == nil then return nil end
  local title_s = meta_str(meta["key-points-title"])
  local list = pandoc.utils.type(kp) == "List" and kp or {kp}
  local entries = {}
  for _, item in ipairs(list) do
    local m = meta_markup(item)
    if m then entries[#entries + 1] = m end
  end
  if #entries == 0 then return nil end
  return "(title: " .. (title_s and literal(title_s) or "none") .. ", items: " .. tuple(entries) .. ")"
end

local function visual_width(text)
  local clean = text:gsub("\\[a-zA-Z]+", "X"):gsub("[%${}_^]", "")
  local units = 0
  for _, cp in utf8.codes(clean) do
    if cp >= 0x2E80 then
      units = units + 1.75
    else
      units = units + 1.0
    end
  end
  return units
end

local function compute_table_columns(tbl)
  local cols = #tbl.colspecs
  local widths_set = {}
  local has_explicit_unequal = false
  for _, spec in ipairs(tbl.colspecs) do
    if type(spec[2]) == "number" and spec[2] > 0 then
      widths_set[#widths_set + 1] = spec[2]
    end
  end
  if #widths_set == cols and cols > 1 then
    local first_w = widths_set[1]
    for _, w in ipairs(widths_set) do
      if math.abs(w - first_w) > 0.005 then
        has_explicit_unequal = true
        break
      end
    end
  elseif #widths_set > 0 and #widths_set ~= cols then
    has_explicit_unequal = true
  end
  if has_explicit_unequal then return nil end
  local head_w, body_w = {}, {}
  local function scan(source, target)
    for _, row in ipairs(source) do
      local x = 1
      for _, cell in ipairs(row.cells) do
        if cell.col_span == 1 and x <= cols then
          local w = visual_width(pandoc.utils.stringify(cell.contents))
          target[x] = math.max(target[x] or 0, w)
        end
        x = x + cell.col_span
      end
    end
  end
  scan(tbl.head.rows, head_w)
  for _, sec in ipairs(tbl.bodies) do
    scan(sec.head, head_w)
    scan(sec.body, body_w)
  end
  local weights = {}
  for i = 1, cols do
    local hw = head_w[i] or 4
    local bw = body_w[i] or 4
    local w
    if bw <= 8.5 then
      w = math.max(5.5, math.min(20.0, hw * 0.72), bw * 0.90)
    else
      w = math.max(6.5, hw * 0.70, math.min(54.0, bw) * 0.74)
    end
    weights[i] = ("%.4f"):format(w)
  end
  return table.concat(weights, ",")
end

local function bind_header_units(tbl)
  local nbsp = utf8.char(0x00A0)
  local function fix_inlines(inlines)
    local out = pandoc.Inlines{}
    local i = 1
    while i <= #inlines do
      local cur = inlines[i]
      if cur.t == "Space" and i + 3 <= #inlines
          and inlines[i + 1].t == "Str" and inlines[i + 1].text == "/"
          and inlines[i + 2].t == "Space"
          and inlines[i + 3].t == "Str" and utf8.len(inlines[i + 3].text) <= 6 then
        local prev = #out > 0 and out[#out] or nil
        if prev and (prev.t == "Math" or (prev.t == "Str" and prev.text:match("^[%a%d_%.]+$"))) then
          out[#out] = pandoc.Str(pandoc.utils.stringify({prev}) ~= "" and "" or "")
          -- Keep prev and bind space + / + unit with NBSP
          out[#out] = prev
          out:insert(pandoc.Str(nbsp .. "/" .. nbsp .. inlines[i + 3].text))
        else
          out:insert(pandoc.Space())
          out:insert(pandoc.Str("/" .. nbsp .. inlines[i + 3].text))
        end
        i = i + 4
      else
        out:insert(cur)
        i = i + 1
      end
    end
    return out
  end
  for _, row in ipairs(tbl.head.rows) do
    for _, cell in ipairs(row.cells) do
      for _, blk in ipairs(cell.contents) do
        if blk.t == "Plain" or blk.t == "Para" then
          blk.content = fix_inlines(blk.content)
        end
      end
    end
  end
end

local function table_row_count(tbl)
  local n = 0
  for _, sec in ipairs(tbl.bodies) do
    n = n + #sec.body
  end
  return n
end

local function group_table_rows(tbl)
  if not tbl.bodies or #tbl.bodies ~= 1 then return "()" end
  local rows = tbl.bodies[1].body
  if #rows < 4 or #tbl.colspecs < 3 then return "()" end
  local labels = {}
  for r_idx, row in ipairs(rows) do
    local first = row.cells[1]
    if not first or first.col_span ~= 1 or first.row_span ~= 1 then
      return "()"
    end
    local txt = trim(pandoc.utils.stringify(first.contents))
    if txt == "" then return "()" end
    labels[r_idx] = txt
  end
  local groups = {}
  local has_multi = false
  local prev_label = nil
  for r_idx, lbl in ipairs(labels) do
    if lbl ~= prev_label then
      if r_idx > 1 then
        groups[#groups + 1] = r_idx - 1
      end
      prev_label = lbl
    else
      has_multi = true
      rows[r_idx].cells[1].contents = pandoc.Blocks{}
    end
  end
  if not has_multi or #groups == 0 then
    return "()"
  end
  local out = {}
  for _, g in ipairs(groups) do out[#out + 1] = tostring(g) end
  return tuple(out)
end

-- Wrap .research-table / .matrix / .figure WITHOUT serializing notes yet,
-- so refs.assign and Cite/Math/Link walks resolve inside notes too.
local function wrap_table_div(div)
  local cls = div.classes[1]
  if cls ~= "research-table" and cls ~= "matrix" and cls ~= "comparison-matrix" then
    return nil
  end
  local first = div.content[1]
  if not first or first.t ~= "Table" then
    error("." .. cls .. " 须以一个 Markdown 表格开始")
  end
  if div.identifier ~= "" then
    if first.identifier ~= "" then error("表格同时具有内外两层标识 #" .. div.identifier) end
    first.identifier = div.identifier
  end
  for _, key in ipairs({"number", "columns", "continued", "mono-columns", "emphasis-columns",
      "numeric-columns", "profile", "wide", "span", "title", "caption-en"}) do
    if div.attributes[key] then first.attributes[key] = div.attributes[key] end
  end
  if #first.caption.long == 0 and div.attributes.title then
    first.caption.long = pandoc.Blocks{pandoc.Plain{pandoc.Str(div.attributes.title)}}
  end
  if cls == "matrix" or cls == "comparison-matrix" then
    first.attributes["rp-matrix"] = "true"
    first.attributes.wide = first.attributes.wide or "true"
    if not first.attributes.profile then first.attributes.profile = "matrix" end
  end
  if div.classes:includes("wide") then first.attributes.wide = "true" end
  if #div.content == 1 then return first end
  local note_blocks = pandoc.Blocks{}
  for i = 2, #div.content do
    local b = div.content[i]
    if b.t == "Div" and (b.classes[1] == "source" or b.classes[1] == "table-note") then
      note_blocks:extend(b.content)
    else
      note_blocks:insert(b)
    end
  end
  return pandoc.Div({first, pandoc.Div(note_blocks, pandoc.Attr("", {"rp-note-payload"}))},
    pandoc.Attr("", {"rp-table-box"}))
end

local function wrap_figure_div(div)
  if div.classes[1] ~= "figure" then return nil end
  local first = div.content[1]
  if not first or first.t ~= "Figure" then
    error(".figure 须以一个图片块开始")
  end
  if div.identifier ~= "" then
    if first.identifier ~= "" then error("图件同时具有内外两层标识 #" .. div.identifier) end
    first.identifier = div.identifier
  end
  for _, key in ipairs({"number", "wide", "span", "placement", "width", "caption-en"}) do
    if div.attributes[key] then first.attributes[key] = div.attributes[key] end
  end
  if div.classes:includes("wide") then first.attributes.wide = "true" end
  if #div.content == 1 then return first end
  local note_blocks = pandoc.Blocks{}
  for i = 2, #div.content do
    local b = div.content[i]
    if b.t == "Div" and (b.classes[1] == "source" or b.classes[1] == "figure-note") then
      note_blocks:extend(b.content)
    else
      error(".figure 仅接受图片后接 .source 或 .figure-note 注释块")
    end
  end
  return pandoc.Div({first, pandoc.Div(note_blocks, pandoc.Attr("", {"rp-note-payload"}))},
    pandoc.Attr("", {"rp-figure-box"}))
end

local theorem_labels = {
  theorem = "定理",
  lemma = "引理",
  proposition = "命题",
  definition = "定义",
  assumption = "假设",
  corollary = "推论",
  remark = "注",
}

local function anchored_inline(element)
  local id = element.identifier
  if id == "" then return nil end
  element.identifier = ""
  return pandoc.RawInline("typst", "#box[" .. common.write({pandoc.Plain({element})}) .. "]" .. anchor(id))
end

local function tex_chunk_to_typst(tex, profile)
  local clean = trim(tex)
  if clean == "" then return "" end
  local rendered = common.normalize_math(pandoc.Math("InlineMath", clean), profile)
  local s
  if rendered.t == "RawInline" then
    s = rendered.text
  else
    s = trim(common.write({pandoc.Plain({rendered})}))
  end
  return trim((s:gsub("^%$%s*", ""):gsub("%s*%$$", "")))
end

local function normalize_math_with_cases(it, profile)
  local tex = it.text
  local s_pos, e_pos = tex:find("\\begin%{cases%}(.-)\\end%{cases%}")
  if not s_pos then
    return common.normalize_math(it, profile)
  end
  local out = {}
  local cursor = 1
  while s_pos do
    if s_pos > cursor then
      local pre = tex_chunk_to_typst(tex:sub(cursor, s_pos - 1), profile)
      if pre ~= "" then out[#out + 1] = pre end
    end
    local inner = tex:sub(s_pos, e_pos):match("\\begin%{cases%}(.-)\\end%{cases%}") or ""
    local rows = {}
    -- Split on \\ (LaTeX row break)
    local start_i = 1
    while true do
      local br_s, br_e = inner:find("\\\\", start_i, true)
      local row_str = br_s and inner:sub(start_i, br_s - 1) or inner:sub(start_i)
      row_str = trim(row_str)
      if row_str ~= "" then
        local cols = {}
        for part in (row_str .. "&"):gmatch("(.-)&") do
          cols[#cols + 1] = tex_chunk_to_typst(part, profile)
        end
        rows[#rows + 1] = table.concat(cols, " & ")
      end
      if not br_s then break end
      start_i = br_e + 1
    end
    out[#out + 1] = "cases(" .. table.concat(rows, ", ") .. ")"
    cursor = e_pos + 1
    s_pos, e_pos = tex:find("\\begin%{cases%}(.-)\\end%{cases%}", cursor)
  end
  if cursor <= #tex then
    local tail = tex_chunk_to_typst(tex:sub(cursor), profile)
    if tail ~= "" then out[#out + 1] = tail end
  end
  local expr = table.concat(out, " ")
  if it.mathtype == "DisplayMath" then
    return pandoc.RawInline("typst", "$ " .. expr .. " $")
  else
    return pandoc.RawInline("typst", "$" .. expr .. "$")
  end
end

local function render_cite(cite_el, has_bib)
  if not has_bib then
    local first_id = cite_el.citations[1] and cite_el.citations[1].id or "?"
    error("文稿包含文献引用 @" .. first_id .. "，但未在 YAML 中配置 bibliography 文件")
  end
  local can_merge = true
  for _, c in ipairs(cite_el.citations) do
    if #c.prefix > 0 or #c.suffix > 0 or c.mode == "AuthorInText" then
      can_merge = false
      break
    end
  end
  if can_merge then
    local parts = {}
    for _, c in ipairs(cite_el.citations) do
      local form = c.mode == "SuppressAuthor" and ', form: "year"' or ""
      parts[#parts + 1] = "#cite(label(" .. literal(c.id) .. ")" .. form .. ")"
    end
    return pandoc.RawInline("typst", table.concat(parts, "") .. ";")
  end
  local chunks = {}
  for _, c in ipairs(cite_el.citations) do
    local pre = #c.prefix > 0 and (common.write({pandoc.Plain(c.prefix)}) .. " ") or ""
    local args = {"label(" .. literal(c.id) .. ")"}
    if c.mode == "AuthorInText" then
      args[#args + 1] = 'form: "prose"'
    elseif c.mode == "SuppressAuthor" then
      args[#args + 1] = 'form: "year"'
    end
    if #c.suffix > 0 then
      local suf = trim(common.write({pandoc.Plain(c.suffix)}))
      suf = suf:gsub("^[,;，；%s]+", "")
      if suf ~= "" then args[#args + 1] = "supplement: [" .. suf .. "]" end
    end
    chunks[#chunks + 1] = pre .. "#cite(" .. table.concat(args, ", ") .. ");"
  end
  return pandoc.RawInline("typst", table.concat(chunks, "；"))
end

function Pandoc(doc)
  local meta = doc.meta
  local orig_title
  local first = doc.blocks[1]
  if not meta.title and first and first.t == "Header" and first.level == 1 then
    orig_title = first.content
    meta.title = first.content
    if not meta.subtitle and not meta["title-en"] and first.attributes.aux then
      meta["title-en"] = first.attributes.aux
    end
    if first.identifier ~= "" then
      meta["rp-title-id"] = common.plain(literal(first.identifier))
    end
    doc.blocks:remove(1)
  end

  if #doc.blocks == 0 and not (meta.title or meta.subtitle or meta["title-en"] or meta.abstract or meta.author) then
    error("Research Paper 没有可排版内容")
  end

  local has_bib = meta.bibliography ~= nil
  local has_citations = false
  local has_nocite_all = false
  local nocite_keys = {}
  if meta.nocite then
    local s = meta_str(meta.nocite) or ""
    if s:find("@%*", 1) then
      has_nocite_all = true
      has_citations = true
    else
      pandoc.Pandoc({pandoc.Plain(meta.nocite)}):walk({
        Cite = function(c)
          for _, item in ipairs(c.citations) do
            nocite_keys[#nocite_keys + 1] = item.id
            has_citations = true
          end
        end,
      })
    end
  end

  -- Pass 1: wrap .figure / .research-table / .matrix while keeping notes as live Pandoc AST
  doc = doc:walk({
    Div = function(div)
      return wrap_figure_div(div) or wrap_table_div(div)
    end,
  })

  -- Pass 2: pre-assign appendix numbering (A1, A2...) for unnumbered elements inside .appendix
  local app_counts = {figure = 0, table = 0, equation = 0}
  doc = doc:walk({
    Div = function(div)
      if div.classes[1] ~= "appendix" then return nil end
      return div:walk({
        Figure = function(fig)
          if not fig.attributes.number then
            app_counts.figure = app_counts.figure + 1
            fig.attributes.number = "A" .. app_counts.figure
            return fig
          end
        end,
        Table = function(tbl)
          if not tbl.attributes.number then
            app_counts.table = app_counts.table + 1
            tbl.attributes.number = "A" .. app_counts.table
            return tbl
          end
        end,
        Div = function(inner)
          if inner.classes[1] == "equation" and not inner.attributes.number then
            app_counts.equation = app_counts.equation + 1
            inner.attributes.number = "A" .. app_counts.equation
            return inner
          end
        end,
      })
    end,
  })

  -- Pass 3: assign sequential numbers & resolve .figure-ref / .table-ref / .equation-ref / .ref
  doc = refs.assign(doc, {
    Figure = function() return "figure" end,
    Table = function() return "table" end,
    Div = function(el) if el.classes[1] == "equation" then return "equation" end end,
  }, true)

  local has_sidenotes = false
  local theorem_counts = {}
  local has_explicit_refs = false

  -- Pass 4: resolve citations, math (incl. \begin{cases}), links (incl. inside notes!), code blocks, headings
  doc = doc:walk({
    Cite = function(el)
      has_citations = true
      return render_cite(el, has_bib)
    end,
    Math = function(it)
      return normalize_math_with_cases(it, "publication")
    end,
    Link = function(link)
      local converted = refs.internal_link(link, common)
      if converted then
        return pandoc.RawInline("typst", converted.text .. ";")
      end
      if #link.content == 1 and link.content[1].t == "Str"
          and link.content[1].text == link.target and link.target:match("^https?://") then
        return pandoc.RawInline("typst", "#url-display(" .. literal(link.target) .. ");")
      end
    end,
    Code = anchored_inline,
    Image = anchored_inline,
    CodeBlock = function(it)
      local lang_name = nil
      for _, cls in ipairs(it.classes) do
        if cls ~= "numbers" and cls ~= "wide" and not cls:match("^numberLines") then
          lang_name = cls
          break
        end
      end
      local lang = lang_name and literal(lang_name) or "none"
      local title = it.attributes.title and literal(it.attributes.title) or "none"
      local numbers = it.attributes.numbers == "true" or it.classes:includes("numbers") or it.classes:includes("numberLines")
      local line_count = select(2, it.text:gsub("\n", "")) + 1
      local max_w = 0
      for line in (it.text .. "\n"):gmatch("([^\n]*)\n") do
        max_w = math.max(max_w, visual_width(line))
      end
      local explicit_wide = it.attributes.wide == "true" or it.classes:includes("wide")
      local auto_wide = (it.attributes.wide ~= "false") and (line_count <= 16) and (max_w > 46)
      local wide = explicit_wide or auto_wide
      local break_wide = wide and (line_count > 16)
      local prefix = break_wide and "// rp-wide-break\n" or ""
      return raw(prefix .. "// rp-code\n#(components.code-panel)(" .. lang .. ", " .. title .. ", "
        .. literal(it.text) .. ", numbers: " .. tostring(numbers) .. ", wide: " .. tostring(wide)
        .. ")" .. anchor(it.identifier))
    end,
    Header = function(h)
      if h.classes:includes("unnumbered") or h.identifier == "refs" then
        return raw("#heading(level: " .. h.level .. ", numbering: none)["
          .. common.write({pandoc.Plain(h.content)}) .. "]" .. anchor(h.identifier))
      end
    end,
  })

  -- Pass 5: now that links/cites/math inside .rp-note-payload are fully resolved, serialize notes and unwrap boxes
  doc = doc:walk({
    Div = function(div)
      local cls = div.classes[1]
      if cls == "rp-figure-box" or cls == "rp-table-box" then
        local target = div.content[1]
        local payload = div.content[2]
        if payload and payload.t == "Div" and #payload.content > 0 then
          target.attributes["rp-note"] = markup(payload.content)
        end
        return target
      end
    end,
  })

  local function render_div(div)
    local cls = div.classes[1]
    local attrs = div.attributes
    local id = div.identifier

    if div.identifier == "refs" or cls == "references" then
      has_explicit_refs = true
      return raw("// rp-refs\n#(components.references-block)(title: "
        .. (attrs.title and literal(attrs.title) or "none") .. ")" .. anchor(id))
    end

    if cls == "equation" then
      if #div.content ~= 1 or not common.display_math(div.content[1]) then
        error(".equation 须只包含一个独立的行间公式")
      end
      local wide = attrs.wide == "true" or div.classes:includes("wide")
      local prefix = wide and "// rp-wide-break\n" or ""
      return raw(prefix .. "#(components.sci-equation)(" .. literal(attrs["dds-number"]) .. ", wide: "
        .. tostring(wide) .. ")" .. markup(div.content) .. anchor(id))
    end

    if cls == "margin-note" or cls == "sidenote" or cls == "term-note" or cls == "glossary" or cls == "key-papers" or cls == "engineering-note" then
      has_sidenotes = true
      local kind = (cls == "term-note" or cls == "glossary") and "term"
        or cls == "key-papers" and "key-papers"
        or cls == "engineering-note" and "engineering"
        or "note"
      local default_label = kind == "term" and "术语 / GLOSSARY"
        or kind == "key-papers" and "代表文献 / KEY PAPERS"
        or kind == "engineering" and "工程提示 / NOTE"
        or "边注 / NOTE"
      local label_s = attrs.label or attrs.title or attrs.kind or default_label
      if attrs.label and attrs.title then
        label_s = attrs.label .. " · " .. attrs.title
      end
      local struct = "(label: " .. literal(label_s) .. ", kind: " .. literal(kind)
        .. ", body: " .. markup(div.content) .. (id ~= "" and (", id: " .. literal(id)) or "") .. ")"
      return raw("// rp-sidenote\n" .. struct)
    end

    if cls == "key-points" or cls == "highlights" then
      local title_s = attrs.title or (cls == "highlights" and "研究亮点 / HIGHLIGHTS" or "研究要点 / KEY POINTS")
      local list_items = {}
      if #div.content == 1 and (div.content[1].t == "BulletList" or div.content[1].t == "OrderedList") then
        for _, entry in ipairs(div.content[1].content) do
          list_items[#list_items + 1] = markup(entry)
        end
      else
        for _, blk in ipairs(div.content) do
          list_items[#list_items + 1] = markup({blk})
        end
      end
      return raw("#(components.key-points-box)((title: " .. literal(title_s)
        .. ", items: " .. tuple(list_items) .. "))" .. anchor(id))
    end

    if cls == "topic-box" or cls == "box" or cls == "synthesis" then
      local label_s = attrs.label or (cls == "synthesis" and "综合判断 / SYNTHESIS" or "专题 / TOPIC BOX")
      local title_s = attrs.title
      local wide = attrs.wide == "true" or div.classes:includes("wide")
      return raw("#(components.topic-box)(" .. literal(label_s) .. ", "
        .. (title_s and literal(title_s) or "none") .. ", wide: " .. tostring(wide) .. ")"
        .. markup(div.content) .. anchor(id))
    end

    if cls == "future-issues" or cls == "summary-points" then
      local default_title = cls == "future-issues" and "未来方向 / Future Directions" or "研究总结 / Summary Points"
      local title_s = attrs.title or default_title
      local wide = attrs.wide == "true" or div.classes:includes("wide")
      local prefix = wide and "// rp-wide-break\n" or ""
      return raw(prefix .. "#(components.summary-list)(" .. literal(title_s) .. ")"
        .. markup(div.content) .. anchor(id))
    end

    if theorem_labels[cls] then
      theorem_counts[cls] = (theorem_counts[cls] or 0) + 1
      local num = attrs.number or tostring(theorem_counts[cls])
      local label_s = theorem_labels[cls] .. " " .. num
      local title_s = attrs.title
      return raw("// rp-theorem\n#(components.theorem-box)(" .. literal(label_s) .. ", "
        .. (title_s and literal(title_s) or "none") .. ")" .. markup(div.content) .. anchor(id))
    end

    if cls == "proof" then
      local title_s = attrs.title or "证明"
      return raw("// rp-proof\n#(components.proof-box)(" .. literal(title_s) .. ")" .. markup(div.content) .. anchor(id))
    end

    if cls == "declarations" then
      local title_s = attrs.title or "声明"
      return raw("#(components.declaration-block)(" .. literal(title_s) .. ")" .. markup(div.content) .. anchor(id))
    end

    if cls == "note" then
      return raw("#(components.note-block)" .. markup(div.content) .. anchor(id))
    end

    if cls == "appendix" then
      local wide = attrs.wide == "true" or div.classes:includes("wide")
      local out = pandoc.Blocks{}
      out:insert(raw("// rp-appendix-enter\n#(components.appendix-enter)()"))
      if id ~= "" then out:insert(raw("#metadata(none)" .. anchor(id))) end
      if wide then
        out:insert(raw("// rp-wide-break\n#(components.wide-block)" .. markup(div.content)))
      else
        out:extend(div.content)
      end
      out:insert(raw("#(components.appendix-exit)()"))
      return out
    end

    if cls == "wide" then
      return raw("// rp-wide-break\n#(components.wide-block)" .. markup(div.content) .. anchor(id))
    end
  end

  -- Pass 6: render Figure, Table, Div
  doc = doc:walk({
    Figure = function(fig)
      local cap = #fig.caption.long > 0 and markup(fig.caption.long) or "none"
      local en_cap = fig.attributes["caption-en"] and ("[" .. fig.attributes["caption-en"] .. "]") or "none"
      local note = fig.attributes["rp-note"] or "none"
      local wide = fig.attributes.wide == "true" or fig.attributes.span == "true" or fig.classes:includes("wide")
      local placement = fig.attributes.placement and literal(fig.attributes.placement) or '"top"'
      local width_arg = fig.attributes.width and literal(fig.attributes.width) or "none"
      return raw("#(components.sci-figure)(" .. literal(fig.attributes["dds-number"]) .. ", "
        .. cap .. ", " .. en_cap .. ", " .. note .. ", wide: " .. tostring(wide)
        .. ", placement: " .. placement .. ", width: " .. width_arg .. ")"
        .. markup(fig.content) .. anchor(fig.identifier))
    end,
    Table = function(tbl)
      local attrs = tbl.attributes
      attrs["no-tail-joiner"] = "true"
      bind_header_units(tbl)
      local is_matrix = attrs["rp-matrix"] == "true"
      local group_breaks = (not is_matrix and not tbl.classes:includes("no-group")) and group_table_rows(tbl) or "()"
      if not attrs.columns then
        local computed = compute_table_columns(tbl)
        if computed then attrs.columns = computed end
      end
      local wide = is_matrix or attrs.wide == "true" or attrs.span == "true"
        or tbl.classes:includes("wide") or #tbl.colspecs >= 5
      local rows_n = table_row_count(tbl)
      local continued = attrs.continued == "true"
      local orig_table = common.table_block(tbl, attrs)
      local tbl_code = orig_table.text
      if group_breaks ~= "()" then
        tbl_code = tbl_code:gsub('(, status: [^)]+)(%))', '%1, group-breaks: ' .. group_breaks .. '%2', 1)
      end
      local note = attrs["rp-note"] or "none"
      local en_cap = attrs["caption-en"] and ("[" .. attrs["caption-en"] .. "]") or "none"
      local placement = attrs.placement and literal(attrs.placement) or '"bottom"'
      -- Keep wide tables in-order with their section so results tables never drift past Conclusions or References.
      local break_wide = wide
      local prefix = break_wide and "// rp-wide-break\n" or ""
      local rendered = prefix .. "// rp-table\n#(components.sci-table-wrap)(wide: " .. tostring(wide)
        .. ", continued: " .. tostring(continued) .. ", break-wide: " .. tostring(break_wide)
        .. ", placement: " .. placement .. ", en-caption: " .. en_cap .. ", note: " .. note .. ")[\n" .. tbl_code .. "\n]"
      return raw(rendered)
    end,
    Div = render_div,
  })

  if has_bib and (has_citations or has_nocite_all) and not has_explicit_refs then
    local insert_pos = #doc.blocks + 1
    for i, b in ipairs(doc.blocks) do
      if b.t == "RawBlock" and b.format == "typst" and b.text:find("components%.appendix%-enter", 1) then
        insert_pos = i
        break
      end
    end
    doc.blocks:insert(insert_pos, raw("// rp-refs\n#(components.references-block)()"))
  end

  if #nocite_keys > 0 and has_bib then
    local hidden = {}
    for _, k in ipairs(nocite_keys) do
      hidden[#hidden + 1] = "#cite(label(" .. literal(k) .. "))"
    end
    doc.blocks:insert(1, raw("#place(hide[" .. table.concat(hidden, "") .. "])"))
  end

  local function is_tag(blk, tag)
    return blk and blk.t == "RawBlock" and blk.format == "typst" and blk.text:find(tag, 1, true) ~= nil
  end

  local function is_short_lead_para(blk)
    if not blk or blk.t ~= "Para" then return false end
    local s = trim(pandoc.utils.stringify(blk))
    if utf8.len(s) > 65 then return false end
    return s:match("[:：]$") ~= nil
  end

  -- Pair theorem+proof, glue short lead-in paragraphs before code/figure/table,
  -- and pair consecutive Review sidenotes locally with adjacent prose paragraphs.
  local paired = pandoc.Blocks{}
  local idx = 1
  while idx <= #doc.blocks do
    local blk = doc.blocks[idx]
    if is_tag(blk, "// rp-sidenote\n") then
      local note_items = {}
      while idx <= #doc.blocks and is_tag(doc.blocks[idx], "// rp-sidenote\n") do
        local nb = doc.blocks[idx]
        local item = trim((nb.text:gsub("^// rp%-sidenote\n", "")))
        note_items[#note_items + 1] = item
        idx = idx + 1
      end
      local main_blks = pandoc.Blocks{}
      local prev = #paired > 0 and paired[#paired] or nil
      if #note_items == 1 and prev and prev.t == "Para" and not is_short_lead_para(prev) then
        main_blks:insert(table.remove(paired))
      else
        local limit = #note_items + 1
        while idx <= #doc.blocks and doc.blocks[idx].t == "Para" and not is_short_lead_para(doc.blocks[idx]) and #main_blks < limit do
          main_blks:insert(doc.blocks[idx])
          idx = idx + 1
        end
        if #main_blks == 0 and prev and prev.t == "Para" and not is_short_lead_para(prev) then
          main_blks:insert(table.remove(paired))
        end
      end
      paired:insert(raw("#(components.sidenote-band)(" .. markup(main_blks) .. ", " .. tuple(note_items) .. ")"))
    elseif is_tag(blk, "// rp-theorem\n") then
      local nxt = doc.blocks[idx + 1]
      local has_proof = is_tag(nxt, "// rp-proof\n")
      blk.text = blk.text:gsub("// rp%-theorem\n", "")
      if has_proof then
        blk.text = blk.text:gsub("^(#%(components%.theorem%-box%)%b())", function(call)
          return call:sub(1, -2) .. ", sticky: true)"
        end, 1)
      end
      paired:insert(blk)
      idx = idx + 1
    elseif is_short_lead_para(blk) then
      local nxt = doc.blocks[idx + 1]
      if is_tag(nxt, "// rp-wide-break\n") and is_tag(nxt, "// rp-code\n") then
        nxt.text = nxt.text:gsub("^// rp%-wide%-break\n// rp%-code\n", "")
        local glued = raw("// rp-wide-break\n#(components.wide-break)(breakable: false)[\n#(components.lead-in)" .. markup({blk}) .. "\n" .. nxt.text .. "\n]")
        paired:insert(glued)
        idx = idx + 2
      elseif is_tag(nxt, "// rp-wide-break\n") and is_tag(nxt, "// rp-table\n") then
        nxt.text = nxt.text:gsub("^// rp%-wide%-break\n// rp%-table\n", "")
        local glued = raw("// rp-wide-break\n#(components.wide-break)(breakable: true)[\n#(components.lead-in)" .. markup({blk}) .. "\n" .. nxt.text .. "\n]")
        paired:insert(glued)
        idx = idx + 2
      elseif is_tag(nxt, "// rp-code\n") or is_tag(nxt, "// rp-table\n") or (nxt and nxt.t == "RawBlock" and nxt.text:find("components.sci-figure", 1, true)) then
        paired:insert(raw("#(components.lead-in)" .. markup({blk})))
        idx = idx + 1
      else
        paired:insert(blk)
        idx = idx + 1
      end
    else
      paired:insert(blk)
      idx = idx + 1
    end
  end

  -- Keep Journal two-column flow continuous across normal sections,
  -- splitting at // rp-wide-break and flushing pending wide floats before Conclusions or References.
  local assembled = pandoc.Blocks{}
  local flow_buf = pandoc.Blocks{}
  local has_wide_float = false
  local function flush_flow(balanced)
    if #flow_buf > 0 then
      local use_bal = balanced and (not has_wide_float)
      local arg = use_bal and "(balanced: true)" or "()"
      assembled:insert(raw("#(components.column-flow)" .. arg .. markup(flow_buf)))
      flow_buf = pandoc.Blocks{}
      has_wide_float = false
    end
  end

  local function is_closing_h1(blk)
    if not (blk and blk.t == "Header" and blk.level == 1) then return false end
    local s = trim(pandoc.utils.stringify(blk)):lower()
    return s:find("结论", 1, true) ~= nil
      or s:find("总结", 1, true) ~= nil
      or s:find("结语", 1, true) ~= nil
      or s:match("^%d*%.?%s*conclusions?") ~= nil
  end

  for _, block in ipairs(paired) do
    if block.t == "RawBlock" and block.format == "typst" and block.text:match("^// rp%-wide%-break\n") then
      flush_flow(true)
      local clean = block.text:gsub("^// rp%-wide%-break\n", ""):gsub("// rp%-code\n", ""):gsub("// rp%-table\n", ""):gsub("// rp%-proof\n", ""):gsub("// rp%-refs\n", "")
      if clean:match("^#%(components%.wide%-break%)") then
        assembled:insert(raw(clean))
      else
        assembled:insert(raw("#(components.wide-break)[\n" .. clean .. "\n]"))
      end
    else
      local is_refs = block.t == "RawBlock" and block.format == "typst" and block.text:match("^// rp%-refs\n") ~= nil
      if has_wide_float and (is_refs or is_closing_h1(block)) then
        flush_flow(false)
      end
      if block.t == "RawBlock" and block.format == "typst" then
        if (block.text:find("components.sci-figure", 1, true) or block.text:find("components.code-panel", 1, true)) and block.text:find("wide: true", 1, true) then
          has_wide_float = true
        end
        block.text = block.text:gsub("^// rp%-appendix%-enter\n", "")
          :gsub("// rp%-code\n", "")
          :gsub("// rp%-table\n", "")
          :gsub("// rp%-proof\n", "")
          :gsub("^// rp%-refs\n", "")
      end
      flow_buf:insert(block)
    end
  end
  flush_flow(false)
  doc.blocks = assembled
  meta = doc.meta

  -- Serialize all metadata into rp-* Typst fields
  if meta.title then
    meta["rp-title"] = common.plain(markup({pandoc.Plain(meta.title)}))
    meta["rp-title-text"] = plain_lit(meta.title)
  elseif orig_title then
    meta["rp-title"] = common.plain(markup({pandoc.Plain(orig_title)}))
    meta["rp-title-text"] = plain_lit(orig_title)
  end
  local sub = meta["title-en"] or meta.subtitle or meta["title-aux"]
  if sub then meta["rp-subtitle"] = common.plain(meta_markup(sub)) end
  if meta["short-title"] then meta["rp-short-title"] = plain_lit(meta["short-title"]) end
  local art_type = meta["article-type"] or meta["doc-type"]
  if art_type then meta["rp-article-type"] = plain_lit(art_type) end

  local authors_tup, author_names_tup = parse_authors(meta)
  meta["rp-authors"] = common.plain(authors_tup)
  meta["rp-author-names"] = common.plain(author_names_tup)
  meta["rp-affiliations"] = common.plain(parse_affiliations(meta))
  if meta.correspondence then meta["rp-correspondence"] = common.plain(meta_markup(meta.correspondence)) end

  for _, k in ipairs({"date", "received", "revised", "accepted", "published", "doi", "journal", "volume", "issue", "pages"}) do
    if meta[k] then meta["rp-" .. k] = plain_lit(meta[k]) end
  end
  if meta.citation then meta["rp-citation"] = common.plain(meta_markup(meta.citation)) end
  if meta.abstract then meta["rp-abstract"] = common.plain(meta_markup(meta.abstract)) end
  if meta["abstract-en"] then meta["rp-abstract-en"] = common.plain(meta_markup(meta["abstract-en"])) end
  if meta.scope then meta["rp-scope"] = common.plain(meta_markup(meta.scope)) end

  local kw = meta_list_strings(meta.keywords)
  if #kw > 0 then
    local lits = {}
    for _, w in ipairs(kw) do lits[#lits + 1] = literal(w) end
    meta["rp-keywords"] = common.plain(tuple(lits))
  end
  local kw_en = meta_list_strings(meta["keywords-en"])
  if #kw_en > 0 then
    local lits = {}
    for _, w in ipairs(kw_en) do lits[#lits + 1] = literal(w) end
    meta["rp-keywords-en"] = common.plain(tuple(lits))
  end

  local kp_tup = parse_key_points(meta)
  if kp_tup then meta["rp-key-points"] = common.plain(kp_tup) end

  for src_key, dst_key in pairs({
    ["funding"] = "rp-funding",
    ["data-availability"] = "rp-data-availability",
    ["conflict-of-interest"] = "rp-conflict",
    ["competing-interests"] = "rp-conflict",
    ["author-contributions"] = "rp-contributions",
    ["acknowledgments"] = "rp-acknowledgments",
  }) do
    if meta[src_key] then meta[dst_key] = common.plain(meta_markup(meta[src_key])) end
  end

  if has_bib then
    local bib_items = pandoc.utils.type(meta.bibliography) == "List" and meta.bibliography or {meta.bibliography}
    local bib_lits = {}
    for _, b in ipairs(bib_items) do
      local s = meta_str(b)
      if s then bib_lits[#bib_lits + 1] = literal(s) end
    end
    meta["rp-bibliography"] = common.plain(tuple(bib_lits))
    meta.bibliography = nil
  end
  if meta.csl then
    meta["rp-csl"] = plain_lit(meta.csl)
    meta.csl = nil
  end
  if meta["cite-style"] then meta["rp-cite-style"] = plain_lit(meta["cite-style"]) end
  if meta["references-title"] then meta["rp-references-title"] = plain_lit(meta["references-title"]) end
  meta["rp-has-citations"] = common.plain(tostring(has_citations))
  meta["rp-bib-full"] = common.plain(tostring(has_nocite_all))
  meta["rp-has-sidenotes"] = common.plain(tostring(has_sidenotes))
  meta["rp-language"] = plain_lit(meta.lang or "zh-CN")
  meta.lang = nil

  return doc
end
