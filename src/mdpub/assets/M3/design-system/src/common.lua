local function literal(value)
  return '"' .. value:gsub('[%c\\"]', function(ch)
    local escapes = {['\\'] = '\\\\', ['"'] = '\\"', ['\n'] = '\\n', ['\t'] = '\\t', ['\r'] = '\\r'}
    return escapes[ch] or ('\\u{%x}'):format(ch:byte())
  end) .. '"'
end

local function raw(text)
  return pandoc.RawBlock("typst", text)
end

local function write(blocks)
  return pandoc.write(pandoc.Pandoc(blocks), "typst", {wrap_text = "none"}):gsub("%s+$", "")
end

local function markup(blocks)
  return "[\n" .. write(blocks) .. "\n]"
end

local function anchor(id)
  return id ~= "" and ("#label(" .. literal(id) .. ")") or ""
end

local function tuple(items)
  return #items > 0 and ("(" .. table.concat(items, ", ") .. ",)") or "()"
end

local function plain(value)
  return pandoc.MetaInlines({pandoc.RawInline("typst", value)})
end

local function display_math(block)
  if not (block and block.t == "Para" and #block.content == 1) then return false end
  local item = block.content[1]
  return (item.t == "Math" and item.mathtype == "DisplayMath")
    or (item.t == "RawInline" and item.format == "typst" and item.text:match("^%$ .+ %$$") ~= nil)
end

local function short_paragraphs(blocks, limit)
  if #blocks == 0 then return false end
  for _, block in ipairs(blocks) do
    if block.t ~= "Para" and block.t ~= "Plain" then return false end
  end
  local complex = false
  pandoc.Pandoc(blocks):walk({
    Image = function() complex = true end,
    Math = function(it)
      if it.mathtype == "DisplayMath" then complex = true end
    end,
  })
  return not complex and utf8.len(pandoc.utils.stringify(blocks)) <= limit
end

local alignments = {AlignLeft = "left", AlignRight = "right", AlignCenter = "center", AlignDefault = "left"}

local function is_han(codepoint)
  return (codepoint >= 0x3400 and codepoint <= 0x9fff) or (codepoint >= 0x20000 and codepoint <= 0x323af)
end

local function protect_table_tail(text)
  if utf8.len(text) < 5 then return text end
  local last = utf8.offset(text, -1)
  if text:sub(last) == "。" or text:sub(last) == "，" or text:sub(last) == "；" or text:sub(last) == "）" then
    last = utf8.offset(text, -2)
  end
  local previous = utf8.offset(text, -1, last)
  if is_han(utf8.codepoint(text, previous)) and is_han(utf8.codepoint(text, last)) then
    return text:sub(1, last - 1) .. utf8.char(0x2060) .. text:sub(last)
  end
  return text
end

local function table_block(tbl, options)
  local widths, aligns, heads, body, feet, observed = {}, {}, {}, {}, {}, {}
  local cols = #tbl.colspecs
  local explicit, total_weight = 0, 0
  for _, spec in ipairs(tbl.colspecs) do
    if type(spec[2]) == "number" and spec[2] > 0 then
      explicit = explicit + 1
      total_weight = total_weight + spec[2]
    end
  end
  for _, spec in ipairs(tbl.colspecs) do
    local fraction = type(spec[2]) == "number" and spec[2] > 0 and spec[2] or
      (explicit > 0 and total_weight / explicit or 1)
    widths[#widths + 1] = ("%.5ffr"):format(fraction)
    aligns[#aligns + 1] = alignments[spec[1]]
  end

  local continuation = options and options.continued == "true" and #tbl.head.rows > 0
  local function marked_columns(name)
    local result = {}
    if not options or not options[name] then return result end
    if options[name]:match("^%s*,") or options[name]:match(",%s*$") or options[name]:find(",%s*,") then
      error(name .. " 需要逗号分隔的列序号")
    end
    for item in options[name]:gmatch("[^,]+") do
      local column = tonumber(item)
      if not column or column % 1 ~= 0 or column < 1 or column > cols then
        error(name .. " 需要有效的列序号")
      end
      result[column] = true
    end
    return result
  end
  local mono, emphasis = marked_columns("mono-columns"), marked_columns("emphasis-columns")
  local numeric = marked_columns("numeric-columns")
  local profile = options and options.profile or "reading"
  for index in pairs(numeric) do
    if mono[index] then error("同一列不能同时作为计量值与编号") end
    aligns[index] = "right"
  end
  local occupied, compact, y = {}, {}, continuation and 1 or 0
  local function rows(target, source, header)
    for _, row in ipairs(source) do
      local x, short = 0, not header
      for _, cell in ipairs(row.cells) do
        while (occupied[x] or 0) > y do x = x + 1 end
        local cols, span = cell.col_span, cell.row_span
        local args = {"x: " .. x, "y: " .. y}
        if cols > 1 then args[#args + 1] = "colspan: " .. cols end
        if span > 1 then args[#args + 1] = "rowspan: " .. span end
        if cols == 1 and numeric[x + 1] then
          args[#args + 1] = "align: right + top"
        elseif cell.alignment ~= "AlignDefault" then
          args[#args + 1] = "align: " .. alignments[cell.alignment] .. (options and " + top" or " + horizon")
        end
        if options and not header and cols == 1 and span == 1 and #cell.contents == 1
            and (cell.contents[1].t == "Plain" or cell.contents[1].t == "Para")
            and utf8.len(pandoc.utils.stringify(cell.contents)) <= 100 then
          args[#args + 1] = "breakable: false"
        end
        local contents = cell.contents
        if options and options["no-tail-joiner"] ~= "true" and not header and #contents == 1 and contents[1].t == "Plain"
            and #contents[1].content == 1 and contents[1].content[1].t == "Str" then
          local value = protect_table_tail(contents[1].content[1].text)
          contents = {pandoc.Plain({pandoc.Str(value)})}
        end
        if options and not header and cols == 1 and numeric[x + 1] and #contents == 1 then
          local row = contents[1]
          local inlines = row.content
          if (row.t == "Plain" or row.t == "Para") and #inlines == 3 and inlines[1].t == "Str"
              and inlines[2].t == "Space" and inlines[3].t == "Str"
              and inlines[1].text:match("%d$") and inlines[3].text:match("^[%a°%%][%a°%%/²³]*$") then
            contents = {pandoc.Plain({pandoc.Str(inlines[1].text .. utf8.char(160) .. inlines[3].text)})}
          end
        end
        local value = markup(contents)
        if cols == 1 then
          local length = utf8.len(pandoc.utils.stringify(cell.contents))
          observed[x + 1] = math.max(observed[x + 1] or 0, length)
        end
        if cell.identifier ~= "" then value = "[#block" .. value .. anchor(cell.identifier) .. "]" end
        if options then
          local role = header and "heading"
            or cols == 1 and (numeric[x + 1] and "numeric"
            or mono[x + 1] and "identifier" or emphasis[x + 1] and "key")
          if role then value = "[#(components.table-cell)(" .. literal(role) .. ")" .. value .. "]" end
        elseif header then
          value = "[#strong" .. value .. "]"
        end
        target[#target + 1] = "table.cell(" .. table.concat(args, ", ") .. ")" .. value
        for col = x, x + cols - 1 do occupied[col] = y + span end
        x = x + cols
        short = short and cols == 1 and span == 1 and
          (#cell.contents == 0 or short_paragraphs(cell.contents, math.max(15, 190 / #widths)))
      end
      compact[y] = short and x == #widths
      y = y + 1
    end
  end

  rows(heads, tbl.head.rows, true)
  local first_data = y
  for _, section in ipairs(tbl.bodies) do
    rows(body, section.head, true)
    rows(body, section.body, false)
  end
  local end_data = y
  rows(feet, tbl.foot.rows, true)
  if explicit == 0 and cols <= 6 then
    for x = 1, cols do
      local weight = math.sqrt(math.max(7, math.min(42, observed[x] or 0)))
      widths[x] = ("%.5ffr"):format(weight)
    end
  end
  if options and options.columns then
    local specified = {}
    for item in options.columns:gmatch("[^,]+") do
      local mm = item:match("^%s*([%d.]+)mm%s*$")
      local weight = tonumber(mm or item)
      if not weight or weight <= 0 or weight >= 1000 then
        error("columns 需要以逗号分隔的正数权重或毫米宽度")
      end
      specified[#specified + 1] = ("%.6f%s"):format(weight, mm and "mm" or "fr")
    end
    if #specified ~= cols or options.columns:find(",%s*,") or options.columns:match("^%s*,")
        or options.columns:match(",%s*$") then
      error(("columns 权重数量须与表格列数一致（收到 %d 项，表格 %d 列）"):format(#specified, cols))
    end
    widths = specified
  end
  -- Keep compact short tables intact and keep short rows together at the ends of longer tables.
  local function bind_rows(start, count)
    if count < 2 then return false end
    for line = start, start + count - 1 do
      if not compact[line] then return false end
    end
    body[#body + 1] = ("table.cell(x: %d, y: %d, rowspan: %d, inset: 0pt, stroke: none, breakable: false)[]")
      :format(#widths, start, count)
    return true
  end
  local data_rows = end_data - first_data
  local bind
  if data_rows <= 6 then
    bind = bind_rows(first_data, data_rows)
  else
    local first_bound = bind_rows(first_data, 3)
    local last_bound = bind_rows(end_data - 3, 3)
    bind = first_bound or last_bound
  end
  local caption = #tbl.caption.long > 0 and markup(tbl.caption.long) or "none"
  local style = ""
  if options then
    if options.stripe and options.stripe ~= "true" and options.stripe ~= "false" then
      error("stripe 须为 true 或 false")
    end
    style = ", number: " .. literal(options["dds-number"]) .. ", stripe: " .. tostring(options.stripe == "true")
      .. ", profile: " .. literal(profile) .. ", continued: " .. tostring(not not continuation)
      .. ", status: " .. (options["dds-status"] and literal(options["dds-status"]) or "none")
  end
  return raw("#(components.data-table)(" .. table.concat({
    tuple(widths), tuple(aligns), tuple(heads), tuple(body), tuple(feet), tostring(first_data),
    tostring(y), tostring(not not bind), caption,
  }, ",\n") .. style .. ")" .. anchor(tbl.identifier))
end

local function normalize_tex_abs(tex)
  -- Convert explicit \lvert...\rvert and unambiguous paired |...| at the same
  -- grouping level into \left|...\right| so Pandoc's TeXMath emits Typst lr(|...|).
  local out = tex:gsub("\\lvert", "\\left|"):gsub("\\rvert", "\\right|")
  local len, i = #out, 1
  local stack = {{pipes = {}}}
  local tokens = {}
  while i <= len do
    local ch = out:sub(i, i)
    if ch == "\\" then
      local j = i + 1
      if j <= len and out:sub(j, j):match("%a") then
        while j <= len and out:sub(j, j):match("%a") do j = j + 1 end
      else
        j = math.min(len + 1, j + 1)
      end
      local cmd = out:sub(i, j - 1)
      if cmd == "\\left" or cmd == "\\right" or cmd:match("^\\[bB]ig") then
        -- Consume following delimiter so its '|' is not treated as a bare pipe.
        local k = j
        while k <= len and out:sub(k, k) == " " do k = k + 1 end
        if k <= len then
          if out:sub(k, k) == "\\" then
            local m = k + 1
            if m <= len and out:sub(m, m):match("%a") then
              while m <= len and out:sub(m, m):match("%a") do m = m + 1 end
            else
              m = math.min(len + 1, m + 1)
            end
            j = m
          else
            j = k + 1
          end
        end
        cmd = out:sub(i, j - 1)
      end
      tokens[#tokens + 1] = cmd
      i = j
    elseif ch == "{" or ch == "(" or ch == "[" then
      tokens[#tokens + 1] = ch
      stack[#stack + 1] = {pipes = {}}
      i = i + 1
    elseif ch == "}" or ch == ")" or ch == "]" then
      tokens[#tokens + 1] = ch
      if #stack > 1 then
        local frame = table.remove(stack)
        if #frame.pipes > 0 and #frame.pipes % 2 == 0 then
          for p = 1, #frame.pipes, 2 do
            local a, b = frame.pipes[p], frame.pipes[p + 1]
            if b > a + 1 then
              tokens[a] = "\\left|"
              tokens[b] = "\\right|"
            end
          end
        end
      end
      i = i + 1
    elseif ch == "|" then
      tokens[#tokens + 1] = ch
      local top = stack[#stack]
      top.pipes[#top.pipes + 1] = #tokens
      i = i + 1
    else
      tokens[#tokens + 1] = ch
      i = i + 1
    end
  end
  local root = stack[1]
  if #root.pipes > 0 and #root.pipes % 2 == 0 then
    for p = 1, #root.pipes, 2 do
      local a, b = root.pipes[p], root.pipes[p + 1]
      if b > a + 1 then
        tokens[a] = "\\left|"
        tokens[b] = "\\right|"
      end
    end
  end
  return table.concat(tokens)
end

local function normalize_math(it, profile)
  local tex = normalize_tex_abs(it.text)
  local ops = {}
  for name in tex:gmatch("\\operatorname%*?%{([%a%d_%-]+)%}") do
    ops[name] = true
  end
  local updated = pandoc.Math(it.mathtype, tex)
  local publication = profile == "publication"
  local has_mathrm = publication and tex:find("\\mathrm", 1, true) ~= nil
  local short_inline = it.mathtype == "InlineMath" and #tex <= (publication and 16 or 14)
    and tex:find("[=<>]") ~= nil
  if next(ops) == nil and not short_inline and not has_mathrm then
    return updated
  end
  local rendered = write({pandoc.Plain({updated})})
  for name, _ in pairs(ops) do
    local escaped = name:gsub("([%-])", "%%%1")
    rendered = rendered:gsub('"' .. escaped .. '"', 'op("' .. name .. '")')
  end
  if has_mathrm then
    rendered = rendered:gsub("upright%(([%a][%a ]+[%a])%)", function(inner)
      if inner:find(" ") then return literal(inner:gsub(" ", "")) end
      return "upright(" .. inner .. ")"
    end)
  end
  if short_inline then
    -- Insert Typst word joiner around relation symbols in short inline math so
    -- inequalities like "c > 0" stay intact without wrapping in box() (which shifts baseline).
    rendered = rendered:gsub(" ([=<>]) ", publication and ' thick class("normal", %1) thick ' or " #sym.wj %1 #sym.wj ")
  end
  return pandoc.RawInline("typst", rendered)
end

return {
  literal = literal,
  raw = raw,
  write = write,
  markup = markup,
  anchor = anchor,
  tuple = tuple,
  plain = plain,
  display_math = display_math,
  short_paragraphs = short_paragraphs,
  table_block = table_block,
  normalize_math = normalize_math,
}
