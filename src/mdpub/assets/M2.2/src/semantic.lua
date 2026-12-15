local dir = pandoc.path.directory(PANDOC_SCRIPT_FILE)
local common = dofile(pandoc.path.join({dir, "../../M3/design-system/src/common.lua"}))
local refs = dofile(pandoc.path.join({dir, "../../M3/design-system/src/references.lua"}))
local literal = common.literal
local raw = common.raw
local write = common.write
local markup = common.markup
local anchor = common.anchor
local tuple = common.tuple
local plain = common.plain
local display_math = common.display_math
local short_paragraphs = common.short_paragraphs
local table_block = common.table_block
local normalize_math = common.normalize_math

local function wrap(name, body, id, arguments)
  return raw("#(components." .. name .. ")(" .. (arguments or "") .. ")" .. markup(body) .. anchor(id))
end

local function label_arg(div)
  if div.attributes["dds-number"] then return literal("(" .. div.attributes["dds-number"] .. ")") end
  return div.attributes.label and literal(div.attributes.label) or "none"
end

local function has_class(block, class)
  return block and block.t == "Div" and block.classes:includes(class)
end

local function note_body(div)
  return "(components.note)(" .. label_arg(div) .. ")" .. markup(div.content) .. anchor(div.identifier)
end

local role_names = {example = true, warning = true, answer = true, definition = true}

local function url_follows(lead, following)
  if not following or following.t ~= "Para" or #following.content ~= 1 or #lead.content == 0 then
    return false
  end
  local item = following.content[1]
  if item.t ~= "RawInline" or not item.text:find("#(components.url)(", 1, true) then return false end
  local name = pandoc.utils.stringify(lead)
  return utf8.len(name) <= 100 and
    ((#lead.content == 1 and lead.content[1].t == "Strong") or name:match(":$") or name:match("：$"))
end

local function equation_follows(lead, following)
  if not (display_math(following) or has_class(following, "equation")) then return false end
  local name = pandoc.utils.stringify(lead)
  return utf8.len(name) <= 240 and (name:match(":$") or name:match("：$"))
end

local function is_narrow_friendly(block)
  if block.t == "Para" or block.t == "Plain" then
    if display_math(block) then return false end
    -- Do not split short title-only lead paragraphs (e.g. inside definition panels or table captions).
    if #block.content == 1 and block.content[1].t == "Strong"
      and utf8.len(pandoc.utils.stringify({block})) <= 28 then
      return false
    end
    local has_media = false
    pandoc.Pandoc({block}):walk({
      Image = function() has_media = true end,
      Math = function(it) if it.mathtype == "DisplayMath" then has_media = true end end,
      RawInline = function(it)
        if it.text:find("#(components.url)(", 1, true) then has_media = true end
      end,
    })
    return not has_media
  elseif block.t == "RawBlock" and block.format == "typst" then
    local t = block.text
    -- Keep standalone notes, panels, and un-noted steps pairable;
    -- annotated blocks that already carry notes handle their own 2-col split in Review.
    if t:find("^#%(components%.annotated%)") ~= nil then
      return t:find(", ())", 1, true) ~= nil
    end
    return t:find("^#%(components%.note%)") ~= nil
      or t:find("^#%(components%.panel%)") ~= nil
  end
  return false
end

local function group_review_flow(blocks)
  local grouped, run, run_chars = pandoc.List(), pandoc.List(), 0
  local function flush()
    if #run == 0 then return end
    if #run >= 2 and run_chars >= 60 then
      local items = {}
      for _, b in ipairs(run) do
        items[#items + 1] = markup({b})
      end
      grouped:insert(raw("#(components.flow-group)(" .. tuple(items) .. ")"))
    else
      for _, b in ipairs(run) do grouped:insert(b) end
    end
    run, run_chars = pandoc.List(), 0
  end
  for _, block in ipairs(blocks) do
    if is_narrow_friendly(block) then
      run:insert(block)
      if block.t == "RawBlock" then
        run_chars = run_chars + math.floor(utf8.len(block.text) * 0.45)
      else
        run_chars = run_chars + utf8.len(pandoc.utils.stringify({block}))
      end
    else
      flush()
      grouped:insert(block)
    end
  end
  flush()
  return grouped
end

local function transform(blocks)
  local output, index = pandoc.List(), 1
  while index <= #blocks do
    local block = blocks[index]
    local next_block = blocks[index + 1]
    local para = block.t == "Para" or block.t == "Plain"
    local step = has_class(block, "step")

    if (para or step or has_class(block, "definition")) and has_class(next_block, "note") then
      local definition = has_class(block, "definition")
      local paragraph = para and pandoc.Blocks({block}) or block.content
      local notes, rendered = pandoc.Blocks{}, {}
      while has_class(blocks[index + 1], "note") do
        index = index + 1
        local note = blocks[index]
        notes:extend(note.content)
        rendered[#rendered + 1] = "[" .. "#" .. note_body(note) .. "]"
      end
      local use_rail = short_paragraphs(paragraph, 360) and short_paragraphs(notes, 180)
      if definition then
        paragraph = {wrap("panel", paragraph, block.identifier, literal("definition") .. ", " .. label_arg(block))}
      end
      output:insert(raw("#(components.annotated)(" .. table.concat({
        step and label_arg(block) or "none", tostring(use_rail), tuple(rendered),
      }, ", ") .. ")" .. markup(paragraph) .. (step and anchor(block.identifier) or "")))
    elseif para and url_follows(block, next_block) then
      output:insert(wrap("keep", {block, next_block}, "", "true"))
      index = index + 1
    elseif para and equation_follows(block, next_block) then
      output:insert(raw("#block(sticky: true)" .. markup({block})))
    elseif block.t == "Table" then
      output:insert(table_block(block))
    elseif block.t == "Div" then
      local class = block.classes[1]
      if class == "note" then
        output:insert(raw("#" .. note_body(block)))
      elseif class == "chapter-nav" and #block.content == 1 and block.content[1].t == "BulletList" then
        output:insert(wrap("chapter-nav", block.content, block.identifier))
      elseif class == "step" then
        output:insert(wrap("annotated", block.content, block.identifier,
          label_arg(block) .. ", " .. tostring(short_paragraphs(block.content, 220)) .. ", ()"))
      elseif role_names[class] then
        output:insert(wrap("panel", block.content, block.identifier, literal(class) .. ", " .. label_arg(block)))
      elseif class == "keep" then
        output:insert(wrap("keep", block.content, block.identifier, tostring(short_paragraphs(block.content, 340))))
      elseif class == "table-caption" then
        output:insert(wrap("table-caption", block.content, block.identifier))
      elseif class == "wide" then
        output:insert(wrap("wide", block.content, block.identifier))
      elseif class == "equation" then
        if #block.content ~= 1 or not display_math(block.content[1]) then
          error(".equation 须只包含一个独立的行间公式")
        end
        output:insert(wrap("formula", block.content, block.identifier, label_arg(block)))
      elseif class == "cards" then
        local cards, can_pair = {}, true
        for _, item in ipairs(block.content) do
          if not has_class(item, "card") then
            can_pair = false
            break
          end
          cards[#cards + 1] = "[#(components.card)(" .. label_arg(item) .. ")" ..
            markup(item.content) .. anchor(item.identifier) .. "]"
          can_pair = can_pair and short_paragraphs(item.content, 190)
        end
        if #cards == #block.content and #cards > 0 then
          output:insert(raw("#(components.cards)(" .. tuple(cards) .. ", " .. tostring(can_pair) .. ")" ..
            anchor(block.identifier)))
        else
          output:insert(block)
        end
      else
        output:insert(block)
      end
    else
      output:insert(block)
    end
    index = index + 1
  end
  return group_review_flow(output)
end

function Pandoc(doc)
  doc = refs.assign(doc, {
    Div = function(el)
      if el.classes[1] == "equation" and el.attributes.number then return "equation" end
    end,
  }, false)
  local meta = doc.meta
  local first = doc.blocks[1]
  if not meta.title and first and first.t == "Header" and first.level == 1 then
    meta.title = first.content
    meta["notes-title-id"] = plain(literal(first.identifier))
    doc.blocks:remove(1)
  end
  if meta.title then
    meta["notes-title"] = meta.title
    meta["notes-title-text"] = plain(literal(pandoc.utils.stringify(meta.title)))
  end
  local author_meta = meta.author
  if author_meta then
    local authors = pandoc.utils.type(author_meta) == "List" and author_meta or {author_meta}
    meta.author = pandoc.MetaList{}
    meta["notes-author-names"] = pandoc.MetaList{}
    for _, author in ipairs(authors) do
      if pandoc.utils.type(author) == "table" then
        error("author 须为名称或名称列表")
      end
      meta.author:insert(author)
      meta["notes-author-names"]:insert(plain(literal(pandoc.utils.stringify(author))))
    end
  end
  if meta.keywords then
    local values = pandoc.utils.type(meta.keywords) == "List" and meta.keywords or {meta.keywords}
    meta["notes-keywords"] = pandoc.MetaList{}
    for _, value in ipairs(values) do
      meta["notes-keywords"]:insert(plain(literal(pandoc.utils.stringify(value))))
    end
  end
  meta["notes-language"] = plain(literal(meta.lang and pandoc.utils.stringify(meta.lang) or "zh-CN"))
  meta.lang = nil -- Typst receives the locale through the entry template.

  local major = 6
  local body = pandoc.Pandoc(doc.blocks):walk({
    Header = function(it) major = math.min(major, it.level) end,
    Math = normalize_math,
    Link = function(it)
      if it.target:sub(1, 1) == "#" and #it.target > 1 then
        return refs.internal_link(it, common)
      elseif #it.content == 1 and it.content[1].t == "Str" and
        it.content[1].text == it.target and it.target:match("^https?://") then
        return pandoc.RawInline("typst", "#(components.url)(" .. literal(it.target) .. ")")
      end
    end,
    CodeBlock = function(it)
      local lang = it.classes[1] and literal(it.classes[1]) or "none"
      return raw("#raw(" .. literal(it.text) .. ", block: true, lang: " .. lang .. ")" .. anchor(it.identifier))
    end,
  })
  meta["notes-major"] = plain(tostring(major))
  return pandoc.Pandoc(body:walk({Blocks = transform}).blocks, meta)
end
