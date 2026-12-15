local dir = pandoc.path.directory(PANDOC_SCRIPT_FILE)
local common_path = pandoc.path.join({dir, "..", "..", "..", "M3", "design-system", "src", "common.lua"})
local common = dofile(common_path)
local literal, raw, anchor = common.literal, common.raw, common.anchor

local function plain(value)
  return common.plain(literal(pandoc.utils.stringify(value)))
end

local function anchored_inline(element)
  local id = element.identifier
  if id == "" then return end
  element.identifier = ""
  return pandoc.RawInline("typst", "#box[" .. common.write({pandoc.Plain({element})}) .. "]" .. anchor(id))
end

function Pandoc(doc)
  if #doc.blocks == 0 and not (doc.meta.title or doc.meta.subtitle or doc.meta.abstract or doc.meta.author or doc.meta.date) then
    error("Editorial Essay 没有可排版内容")
  end
  local meta = doc.meta
  local first = doc.blocks[1]
  if not meta.title and first and first.t == "Header" and first.level == 1 then
    meta.title = first.content
    if not meta.subtitle and first.attributes.subtitle then meta.subtitle = first.attributes.subtitle end
    meta["essay-title-id"] = plain(first.identifier)
    doc.blocks:remove(1)
  end
  if meta.title then meta["essay-title-text"] = plain(meta.title) end
  if meta.subtitle then meta.subtitle = plain(meta.subtitle) end
  if meta["short-title"] then meta["short-title"] = plain(meta["short-title"]) end
  if meta["essay-type"] then meta["essay-type"] = plain(meta["essay-type"]) end
  if meta.abstract then meta.abstract = plain(meta.abstract) end
  if meta.lang then meta["essay-language"] = plain(meta.lang) end
  meta.lang = nil
  doc = pandoc.Pandoc(doc.blocks, meta):walk({
    Math = function(it) return common.normalize_math(it, "publication") end,
    Link = function(link)
      if link.target:sub(1, 1) == "#" then return end
      if #link.content == 1 and link.content[1].t == "Str" and link.content[1].text == link.target
          and link.target:match("^https?://") then
        return pandoc.RawInline("typst", "#url-display(" .. literal(link.target) .. ")")
      end
    end,
    Code = anchored_inline,
    Image = anchored_inline,
    CodeBlock = function(it)
      return raw("#raw(" .. literal(it.text) .. ", block: true, lang: "
        .. literal(it.classes[1] or "none") .. ")" .. anchor(it.identifier))
    end,
  })
  return doc
end
