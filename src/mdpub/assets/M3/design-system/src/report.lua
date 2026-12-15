
local dir = pandoc.path.directory(PANDOC_SCRIPT_FILE)
local common = dofile(pandoc.path.join({dir, "common.lua"}))
local refs = dofile(pandoc.path.join({dir, "references.lua"}))
local literal, raw, markup, anchor = common.literal, common.raw, common.markup, common.anchor
local attributes_for = {["figure"] = "Figure", ["technical-table"] = "Table"}
local evidence = {measured = "measured", specification = "vendor", illustrative = "schematic", pending = "draft"}

local function status(value)
  if not value then return nil end
  if not evidence[value] then error("未知证据性质 " .. value) end
  return evidence[value]
end

local function annotate(div)
  local tag = attributes_for[div.classes[1]]
  if not tag then return end
  local first = div.content[1]
  local has_lead = tag == "Figure" and first and first.t == "Div" and first.classes[1] == "lead"
  local figure_index = has_lead and 2 or 1
  local child = div.content[figure_index]
  if not child or child.t ~= tag then
    error("." .. div.classes[1] .. " 须以一个 " .. tag .. " 开始")
  end
  if div.identifier ~= "" then
    if child.identifier ~= "" then error("对象同时具有内外两层标识 #" .. div.identifier) end
    child.identifier = div.identifier
  end
  for _, key in ipairs({"number", "columns", "stripe", "continued", "status", "mono-columns", "emphasis-columns", "numeric-columns", "profile"}) do
    if div.attributes[key] then child.attributes[key] = div.attributes[key] end
  end
  if child.attributes.status then child.attributes["dds-status"] = status(child.attributes.status) end
  local rest = pandoc.Blocks{}
  for i = figure_index + 1, #div.content do rest:insert(div.content[i]) end
  if tag == "Figure" and (has_lead or #rest > 0) then
    for _, block in ipairs(rest) do
      if block.t ~= "Div" or block.classes[1] ~= "source" then
        error(".figure 中的图片之后只接受 .source")
      end
    end
    local content = pandoc.Blocks{}
    if has_lead then
      if not common.short_paragraphs(first.content, 260) then
        error(".lead 须包含简短的图前段落（最多 260 字符）")
      end
      content:insert(first)
    end
    child.attributes["dds-figure-group"] = "true"
    content:insert(child)
    for _, block in ipairs(rest) do
      block.classes[1] = "exhibit-source"
      content:insert(block)
    end
    return pandoc.Div(content, pandoc.Attr("", {"figure-with-context"}))
  end
  return pandoc.Blocks({child, table.unpack(rest)})
end

local function caption(block)
  return #block.caption.long > 0 and markup(block.caption.long) or "none"
end

local function run(name, args, content, id)
  return raw("#(components." .. name .. ")(" .. args .. ")" .. markup(content) .. anchor(id))
end

local function figure(fig, notes)
  local badge = fig.attributes["dds-status"] or status(fig.attributes.status)
  local detail = notes and markup(notes) or "none"
  return run("exhibit", literal(fig.attributes["dds-number"]) .. ", " .. caption(fig)
    .. ", " .. (badge and literal(badge) or "none") .. ", " .. detail, fig.content, fig.identifier)
end

local function reference(id, targets)
  if not id then return "none, none" end
  local target = targets[id]
  if not target then error("找不到带编号的引用目标 #" .. id) end
  return literal(id) .. ", " .. literal(refs.display(target))
end

local function render_div(div, targets)
  local class = div.classes[1]
  local args = div.attributes
  if class == "equation" then
    if #div.content ~= 1 or not common.display_math(div.content[1]) then
      error(".equation 须只包含一个独立的行间公式")
    end
    return run("formula", literal(args["dds-number"]), div.content, div.identifier)
  elseif evidence[class] then
    return run("evidence", literal(evidence[class]) .. ", " .. literal(class) .. ", "
      .. (args.label and literal(args.label) or "none"), div.content, div.identifier)
  elseif class == "source" or class == "keep" or class == "opener" or class == "note" then
    return run(class, "", div.content, div.identifier)
  elseif class == "wide" then
    return raw("#block(width: 100%, breakable: true)" .. markup(div.content) .. anchor(div.identifier))
  elseif class == "figure-with-context" then
    local body, notes = pandoc.Blocks{}, pandoc.Blocks{}
    local fig
    for _, block in ipairs(div.content) do
      if block.t == "Figure" then fig = block
      elseif block.t == "Div" and block.classes[1] == "exhibit-source" then
        if block.identifier ~= "" then notes:insert(raw("#metadata(none)" .. anchor(block.identifier))) end
        notes:extend(block.content)
      else body:insert(block) end
    end
    local rendered = figure(fig, #notes > 0 and notes or nil)
    if #body == 0 then return rendered end
    body:insert(rendered)
    return run("figure-group", "", body, "")
  elseif class == "lead" then
    return run("figure-lead", "", div.content, div.identifier)
  elseif class == "clause" or class == "prose" then
    local heading = div.content[1]
    if not heading or heading.t ~= "Header" or #div.content < 2 or (class == "clause" and not args.code) then
      error("." .. class .. " 须提供起始标题及正文；.clause 还须提供 code")
    end
    local title = "[" .. common.write({pandoc.Plain(heading.content)}) .. "]"
    if heading.identifier ~= "" then
      title = "[#box(width: 0pt, height: 0pt)[#metadata(none)" .. anchor(heading.identifier) .. "]#" .. title .. "]"
    end
    local code = literal(args.code or "")
    local options = class == "clause" and reference(args.ref, targets)
      or (tostring(args.sticky == "true") .. ", " .. tostring(div.classes:includes("summary")))
    local body = pandoc.Blocks{}
    for i = 2, #div.content do body:insert(div.content[i]) end
    return run(class, code .. ", " .. title .. ", " .. options, body, div.identifier)
  elseif class == "analysis" then
    if #div.content ~= 3 then error(".analysis 需要依次提供方法、图件、解读三个块") end
    local items = {}
    for _, block in ipairs(div.content) do items[#items + 1] = markup({block}) end
    return raw("#(components.analysis)(" .. table.concat(items, ", ") .. ")" .. anchor(div.identifier))
  elseif class == "strip" then
    return run("strip", literal(args.label or ""), div.content, div.identifier)
  elseif class == "ledger" then
    local items = {}
    for _, item in ipairs(div.content) do
      if item.t ~= "Div" or item.classes[1] ~= "metric" or not item.attributes.value or not item.attributes.ref then
        error(".ledger 须包含有 value 和 ref 的 .metric")
      end
      items[#items + 1] = "(components.metric)(" .. literal(item.attributes.value) .. ", "
        .. markup(item.content) .. ", " .. reference(item.attributes.ref, targets) .. ", "
        .. literal(status(item.attributes.status or "pending")) .. ")"
    end
    if #items == 0 then error(".ledger 至少需要一个 .metric") end
    return raw("#(components.ledger)(" .. common.tuple(items) .. ")" .. anchor(div.identifier))
  elseif class == "pair" or class == "inset-pair" then
    local items = {}
    for _, child in ipairs(div.content) do
      if child.t ~= "Div" or child.classes[1] ~= "column" then
        error(".pair 须包含两段 .column")
      end
      items[#items + 1] = "[#block" .. markup(child.content) .. anchor(child.identifier) .. "]"
    end
    if #items ~= 2 then error(".pair 须包含两段 .column") end
    return raw("#(components." .. class .. ")(" .. table.concat(items, ", ") .. ")" .. anchor(div.identifier))
  elseif class == "columns" then
    local result, narrow = pandoc.Blocks{}, pandoc.Blocks{}
    local function flush()
      if #narrow > 0 then
        result:insert(run("column-flow", "", narrow, ""))
        narrow = pandoc.Blocks{}
      end
    end
    for _, item in ipairs(div.content) do
      if item.t == "RawBlock" and item.text:match("^// dds%-wide\n") then
        flush()
        result:insert(item)
      else
        narrow:insert(item)
      end
    end
    flush()
    return raw("#block(width: 100%, breakable: true)" .. markup(result) .. anchor(div.identifier))
  end
end

local function prepare_wide(div, targets)
  if div.classes[1] == "wide" then
    local rendered = render_div(div, targets)
    return raw("// dds-wide\n" .. rendered.text)
  end
  return render_div(div, targets)
end

local function plain(value)
  return common.plain(literal(pandoc.utils.stringify(value)))
end

local function anchored_inline(element)
  local id = element.identifier
  if id == "" then return end
  element.identifier = ""
  local content = common.write({pandoc.Plain({element})})
  return pandoc.RawInline("typst", "#box[" .. content .. "]" .. anchor(id))
end

function Pandoc(doc)
  local original = doc.meta
  if #doc.blocks == 0 and not (original.title or original.subtitle or original.abstract or original.author or original.date) then
    error("技术报告没有可排版内容")
  end
  doc = doc:walk({Div = annotate})
  local targets
  doc, targets = refs.assign(doc, {
    Figure = function() return "figure" end,
    Table = function() return "table" end,
    Div = function(el) if el.classes[1] == "equation" then return "equation" end end,
  }, true)

  local meta = doc.meta
  local first = doc.blocks[1]
  if not meta.title and first and first.t == "Header" and first.level == 1 then
    meta.title = first.content
    if not meta["title-aux"] then meta["title-aux"] = first.attributes.aux end
    meta["report-title-id"] = common.plain(literal(first.identifier))
    doc.blocks:remove(1)
  end
  if meta["report-meta"] then
    local entries = {}
    local values = meta["report-meta"]
    if pandoc.utils.type(values) ~= "List" then error("report-meta 须为 label/value 列表") end
    for _, entry in ipairs(values) do
      if type(entry) ~= "table" or not entry.label or not entry.value then
        error("report-meta 每项须提供 label 和 value")
      end
      entries[#entries + 1] = "(" .. literal(pandoc.utils.stringify(entry.label)) .. ", "
        .. literal(pandoc.utils.stringify(entry.value)) .. ")"
    end
    meta["dds-meta"] = common.plain(common.tuple(entries))
  end
  if meta["evidence-legend"] == true then meta["dds-evidence"] = common.plain("true") end
  if meta["report-edition"] then meta["report-edition"] = plain(meta["report-edition"]) end
  if meta["title-aux"] then meta["title-aux"] = plain(meta["title-aux"]) end
  if meta.title then meta["report-title-text"] = plain(meta.title) end
  if meta["short-title"] then meta["short-title"] = plain(meta["short-title"]) end
  if meta["report-id"] then meta["report-id"] = plain(meta["report-id"]) end
  if meta.revision then meta.revision = plain(meta.revision) end
  meta["report-language"] = plain(meta.lang or "zh-CN")
  meta.lang = nil

  doc = pandoc.Pandoc(doc.blocks, meta):walk({
    Header = function(heading)
      local aux = heading.attributes.aux
      if not aux or aux == "" or heading.classes:includes("chapter") then return end
      heading.content:insert(pandoc.RawInline("typst", "#(components.aux-title)(" .. literal(aux) .. ")"))
      return heading
    end,
    Math = function(it) return common.normalize_math(it, "publication") end,
    Link = function(link)
      if link.attributes.source and link.target:sub(1, 1) ~= "#" then
        return pandoc.RawInline("typst", "#(components.source-ref)(" .. literal(link.attributes.source)
          .. ", " .. literal(link.target) .. ")[" .. common.write({pandoc.Plain(link.content)}) .. "]")
      end
      local converted = refs.internal_link(link, common)
      if converted then return converted end
      if #link.content == 1 and link.content[1].t == "Str"
          and link.content[1].text == link.target and link.target:match("^https?://") then
        return pandoc.RawInline("typst", "#url-display(" .. literal(link.target) .. ")")
      end
    end,
    Code = anchored_inline,
    Image = anchored_inline,
    CodeBlock = function(it)
      local lang = it.classes[1] and literal(it.classes[1]) or "none"
      return raw("#raw(" .. literal(it.text) .. ", block: true, lang: " .. lang .. ")" .. anchor(it.identifier))
    end,
  })
  return doc:walk({
    Figure = function(fig)
      if not fig.attributes["dds-figure-group"] then return figure(fig) end
    end,
    Table = function(tbl)
      return common.table_block(tbl, tbl.attributes)
    end,
    Header = function(heading)
      if not heading.classes:includes("chapter") then return end
      local a = heading.attributes
      return raw("#(components.chapter)(" .. literal(a.code or "") .. ", " .. literal(a.aux or "")
        .. ", " .. markup({pandoc.Plain(heading.content)}) .. ", "
        .. (a.deck and literal(a.deck) or "none") .. ")" .. anchor(heading.identifier))
    end,
    Div = function(div) return prepare_wide(div, targets) end,
  })
end
