
local prefixes = {figure = "图", table = "表", equation = "式"}

local function fragment(target)
  return target:sub(2):gsub("%%(%x%x)", function(hex) return string.char(tonumber(hex, 16)) end)
end

local function display(target)
  return target.kind == "equation" and ("式（" .. target.number .. "）")
    or (prefixes[target.kind] .. " " .. target.number)
end

local function assign(doc, handlers, strict)
  local ids, numbers, counts, seen = {}, {}, {}, {}
  local filter = {traverse = "topdown"}
  local function register(element)
    local id = element.identifier
    if not id or id == "" then return end
    if strict and seen[id] then error("重复标识 #" .. id) end
    seen[id] = true
  end
  for _, tag in ipairs({"Header", "Span", "Div", "Table", "Figure", "Image", "Link", "Code", "CodeBlock", "Cell", "Row", "TableHead", "TableBody", "TableFoot"}) do
    filter[tag] = function(element)
      register(element)
      local handler = handlers[tag]
      local kind = handler and handler(element)
      if not kind then return end
      counts[kind] = (counts[kind] or 0) + 1
      local number = element.attributes.number
      if number == nil or number == "auto" then number = tostring(counts[kind]) end
      if not number:match("^[a-zA-Z0-9][a-zA-Z0-9.%-]*$") then
        error("无效编号 " .. number .. "（#" .. element.identifier .. "）")
      end
      numbers[kind] = numbers[kind] or {}
      if numbers[kind][number] then error("重复编号 " .. prefixes[kind] .. " " .. number) end
      numbers[kind][number] = true
      element.attributes["dds-number"] = number
      if element.identifier ~= "" then
        ids[element.identifier] = {kind = kind, number = number}
      end
      return element
    end
  end
  local numbered = doc:walk(filter)
  return numbered:walk({
    Link = function(link)
      if link.target:sub(1, 1) ~= "#" then return end
      local id = fragment(link.target)
      local wanted = link.classes:includes("ref") and "" or nil
      for _, kind in ipairs({"figure", "table", "equation"}) do
        if link.classes:includes(kind .. "-ref") then wanted = kind end
      end
      if wanted ~= nil then
        local target = ids[id]
        if not target then error("找不到带编号的引用目标 #" .. id) end
        if wanted ~= "" and wanted ~= target.kind then error("引用类型与目标不符 #" .. id) end
        link.content = pandoc.Inlines({pandoc.Str(display(target))})
      elseif strict and not seen[id] then
        error("找不到内部链接目标 #" .. id)
      end
      return link
    end,
  }), ids
end

local function internal_link(link, shared)
  if link.target:sub(1, 1) ~= "#" or #link.target < 2 then return end
  return pandoc.RawInline("typst", "#link(label(" .. shared.literal(fragment(link.target)) .. "))["
    .. shared.write({pandoc.Plain(link.content)}) .. "]")
end

return {assign = assign, internal_link = internal_link, display = display}
