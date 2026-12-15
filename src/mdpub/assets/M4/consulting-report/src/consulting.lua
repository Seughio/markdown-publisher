local dir = pandoc.path.directory(PANDOC_SCRIPT_FILE)
local common_path = pandoc.path.join({dir, "..", "..", "..", "M3", "design-system", "src", "common.lua"})
local common = dofile(common_path)
local literal, raw, anchor = common.literal, common.raw, common.anchor

local function plain(value)
  return common.plain(literal(pandoc.utils.stringify(value)))
end

local function cards(div, kind)
  local entries = {}
  for _, card in ipairs(div.content) do
    if card.t ~= "Div" or not card.attributes.value or not card.attributes.label then
      error("." .. kind .. " 的每项须是包含 value 和 label 属性的 .card")
    end
    local args = {"value: " .. literal(pandoc.utils.stringify(card.attributes.value)),
      "label: " .. literal(pandoc.utils.stringify(card.attributes.label))}
    args[#args + 1] = "note: " .. (card.attributes.note
      and literal(pandoc.utils.stringify(card.attributes.note)) or "none")
    if kind == "insights" then
      args[#args + 1] = "body: " .. common.markup(card.content)
    else
      args[#args + 1] = "body: none"
    end
    entries[#entries + 1] = "(" .. table.concat(args, ", ") .. ")"
  end
  if #entries ~= 3 then error("." .. kind .. " 须恰好包含 3 个 .card") end
  return raw("#(components." .. (kind == "kpis" and "kpi-strip" or "insight-grid")
    .. ")( (" .. table.concat(entries, ", ") .. ",) )" .. anchor(div.identifier))
end

function Pandoc(doc)
  local meta = doc.meta
  local first = doc.blocks[1]
  if not meta.title and first and first.t == "Header" and first.level == 1 then
    meta.title = first.content
    meta["consulting-title-id"] = plain(first.identifier)
    doc.blocks:remove(1)
  end
  if #doc.blocks == 0 and not (meta.title or meta.subtitle or meta.abstract or meta.author or meta.date) then
    error("Consulting Report 没有可排版内容")
  end
  if meta.title then meta["consulting-title-text"] = plain(meta.title) end
  for _, key in ipairs({"subtitle", "short-title", "report-id", "report-category", "report-series",
      "organization", "confidentiality"}) do
    if meta[key] then meta[key] = plain(meta[key]) end
  end
  if meta.lang then meta["consulting-language"] = plain(meta.lang) end
  meta.lang = nil

  local table_number = 0
  doc = doc:walk({
    Math = function(it) return common.normalize_math(it, "publication") end,
    Link = function(link)
      if link.target:sub(1, 1) == "#" then return end
      if #link.content == 1 and link.content[1].t == "Str" and link.content[1].text == link.target
          and link.target:match("^https?://") then
        return pandoc.RawInline("typst", "#url-display(" .. literal(link.target) .. ")")
      end
    end,
    Code = function(element)
      local id = element.identifier
      if id == "" then return end
      element.identifier = ""
      return pandoc.RawInline("typst", "#box[" .. common.write({pandoc.Plain({element})}) .. "]" .. anchor(id))
    end,
    Image = function(element)
      local id = element.identifier
      if id == "" then return end
      element.identifier = ""
      return pandoc.RawInline("typst", "#box[" .. common.write({pandoc.Plain({element})}) .. "]" .. anchor(id))
    end,
    CodeBlock = function(it)
      return raw("#raw(" .. literal(it.text) .. ", block: true, lang: "
        .. literal(it.classes[1] or "none") .. ")" .. anchor(it.identifier))
    end,
    Table = function(table)
      table_number = table_number + 1
      table.attributes["dds-number"] = string.format("%02d", table_number)
      if #table.colspecs == 5 and table_number == 2 then
        table.attributes.columns = ".10,.34,.18,.16,.22"
      end
      table = table:walk({
        Str = function(item)
          local value = item.text
          if value == "P0" or value == "P1" or value == "需处置" or value == "关注"
              or value == "可控" or value == "上升" then
            return pandoc.RawInline("typst", "#(components.status-badge)(" .. literal(value) .. ")[" .. value .. "]")
          elseif value:match("^−%d+$") or value:match("^%-%d+$") then
            return pandoc.RawInline("typst", "#text(fill: rgb(\"#B83A2D\"), weight: \"bold\")[" .. value .. "]")
          end
        end,
      })
      return common.table_block(table, table.attributes)
    end,
    Div = function(div)
      local class = div.classes[1]
      if class == "exhibit" then
        return raw("#block(breakable: false)" .. common.markup(div.content) .. anchor(div.identifier))
      elseif class == "decision" or class == "finding" or class == "exhibit-note" then
        return raw("#(components." .. class .. ")" .. common.markup(div.content) .. anchor(div.identifier))
      elseif class == "kpis" or class == "insights" then
        return cards(div, class)
      end
    end,
  })
  local kpi
  for index = #doc.blocks, 1, -1 do
    local block = doc.blocks[index]
    if block.t == "RawBlock" and block.format == "typst" and block.text:find("components.kpi%-strip") then
      kpi = block
      doc.blocks:remove(index)
    end
  end
  if kpi then doc.blocks:insert(1, kpi) end
  return doc
end
