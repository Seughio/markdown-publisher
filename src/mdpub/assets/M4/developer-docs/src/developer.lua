local dir = pandoc.path.directory(PANDOC_SCRIPT_FILE)
local common_path = pandoc.path.join({dir, "..", "..", "..", "M3", "design-system", "src", "common.lua"})
local common = dofile(common_path)
local literal, raw, anchor = common.literal, common.raw, common.anchor

local function plain(value)
  return common.plain(literal(pandoc.utils.stringify(value)))
end

local function trim(s)
  return (s:gsub("^%s+", ""):gsub("%s+$", ""))
end

local function count_lines(text)
  local total, nonempty = 0, 0
  local normalized = text:gsub("\r\n", "\n"):gsub("\n$", "")
  for line in (normalized .. "\n"):gmatch("([^\n]*)\n") do
    total = total + 1
    if line:match("%S") then
      nonempty = nonempty + 1
    end
  end
  return math.max(1, total), nonempty
end

local function classify_code(language, text, explicit_kind)
  if explicit_kind and explicit_kind ~= "" then
    return explicit_kind
  end
  local lang = language:lower()
  if lang == "tree" or lang == "dir" or lang == "directory"
      or text:find("├──", 1, true) or text:find("└──", 1, true)
      or (text:find("│", 1, true) and text:find("─", 1, true)) then
    return "tree"
  end
  if lang == "output" or lang == "log" or lang == "stderr" or lang == "stdout"
      or lang == "console" or lang == "traceback" then
    return "output"
  end
  local total, nonempty = count_lines(text)
  if lang == "sh" or lang == "bash" or lang == "zsh" or lang == "shell"
      or lang == "powershell" or lang == "pwsh" or lang == "ps1"
      or lang == "cmd" or lang == "bat" then
    if nonempty <= 1 and not text:find("\n") then
      return "command"
    end
    return "shell"
  end
  if lang == "json" or lang == "yaml" or lang == "yml" or lang == "toml"
      or lang == "ini" or lang == "xml" then
    return "config"
  end
  if lang == "" or lang == "text" or lang == "txt" or lang == "plain" then
    return "signature"
  end
  if (lang == "python" or lang == "py")
      and text:match("^%s*def%s+")
      and (text:match("%)[^:]*:%s*\n%s*%.%.%.%s*$") or text:match("%)[^:]*:%s*%.%.%.%s*$")) then
    return "signature"
  end
  return "listing"
end

local function powershell_breaks_line(line, width)
  local quote = nil
  local last_safe_break = nil
  local first_overflow_break = nil
  local indent_length = #(line:match("^%s*") or "")
  local index = 1
  while index <= #line do
    local character = line:sub(index, index)
    if quote == "'" then
      if character == "'" then
        if line:sub(index + 1, index + 1) == "'" then
          index = index + 1
        else
          quote = nil
        end
      end
    elseif quote == '"' then
      if character == "`" then
        index = index + 1
      elseif character == '"' then
        quote = nil
      end
    elseif character == "`" then
      index = index + 1
    elseif character == "'" or character == '"' then
      if quote == nil then quote = character end
    elseif character:match("%s") and quote == nil and index > indent_length then
      if index <= width then
        last_safe_break = index
      elseif not first_overflow_break and index <= width + 18 then
        first_overflow_break = index
      end
    end
    if index >= width then
      break
    end
    index = index + 1
  end
  return last_safe_break or first_overflow_break
end

local function wrap_powershell_line(line, width)
  local indent = line:match("^%s*") or ""
  local continuation = line:match("%s`%s*$") ~= nil
  local content = line:gsub("%s*`%s*$", "")
  local wrapped = {}
  while #content > width do
    local split_at = powershell_breaks_line(content, width)
    if not split_at or split_at <= #indent then break end
    wrapped[#wrapped + 1] = content:sub(1, split_at - 1):gsub("%s+$", "") .. " `"
    content = indent .. "  " .. content:sub(split_at + 1):gsub("^%s+", "")
  end
  if continuation then
    content = content:gsub("%s+$", "") .. " `"
  end
  wrapped[#wrapped + 1] = content
  return wrapped
end

local function preserve_powershell_layout(language, text, kind)
  local lang = language:lower()
  if kind ~= "command" and kind ~= "shell" then return text end
  if lang ~= "powershell" and lang ~= "pwsh" and lang ~= "ps1" then return text end

  local wrapped = {}
  for line in (text .. "\n"):gmatch("([^\n]*)\n") do
    for _, part in ipairs(wrap_powershell_line(line, 58)) do
      wrapped[#wrapped + 1] = part
    end
  end
  if wrapped[#wrapped] == "" then table.remove(wrapped) end
  return table.concat(wrapped, "\n")
end

local function code_block(block)
  local language = block.classes[1] or ""
  local title = block.attributes.title
  local kind = classify_code(language, block.text, block.attributes.kind)
  local source = preserve_powershell_layout(language, block.text, kind)
  local total_lines = count_lines(source)

  local numbers
  if block.attributes.numbers == "true" then
    numbers = true
  elseif block.attributes.numbers == "false" then
    numbers = false
  else
    numbers = (kind == "listing" or kind == "config") and total_lines >= 8
  end

  local show_header
  if block.attributes.header == "true" then
    show_header = true
  elseif block.attributes.header == "false" then
    show_header = false
  elseif kind == "command" then
    show_header = false
  else
    show_header = title ~= nil and title ~= ""
  end

  local title_arg = title and literal(title) or "none"
  return raw("#(components.code-panel)(" .. literal(language) .. ", " .. title_arg
    .. ", " .. literal(source)
    .. ", kind: " .. literal(kind)
    .. ", numbers: " .. tostring(numbers)
    .. ", show-header: " .. tostring(show_header)
    .. ")" .. anchor(block.identifier))
end

local function semantic_table_columns(tbl)
  local kind = tbl.attributes["table-kind"]
  if kind == "api-params" then return ".25,.20,.20,.35" end
  if kind == "module-roles" then return ".27,.18,.55" end
  if kind == "cli-params" then return ".30,.30,.40" end
  if kind == "troubleshooting" then return ".30,.70" end

  local header = tbl.head.rows[1]
  if not header then return nil end
  local cols = {}
  for _, cell in ipairs(header.cells) do
    cols[#cols + 1] = trim(pandoc.utils.stringify(cell.contents)):lower()
  end
  if #cols == 4 and (cols[1] == "参数" or cols[1] == "parameter")
      and (cols[2] == "类型" or cols[2] == "type")
      and (cols[3] == "默认值" or cols[3] == "default") then
    return ".25,.20,.20,.35"
  end
  if #cols == 3 and (cols[1] == "模块" or cols[1] == "module")
      and (cols[2] == "所属层" or cols[2] == "layer") then
    return ".27,.18,.55"
  end
  if #cols == 3 and (cols[1] == "参数" or cols[1] == "option" or cols[1] == "flag")
      and (cols[2] == "行为" or cols[2] == "behavior")
      and (cols[3] == "校验" or cols[3] == "validation") then
    return ".30,.30,.40"
  end
  if #cols == 2 and (cols[1] == "症状" or cols[1] == "symptom")
      and (cols[2] == "优先检查" or cols[2] == "check") then
    return ".30,.70"
  end
  return nil
end

function Pandoc(doc)
  local meta = doc.meta
  local first = doc.blocks[1]
  if not meta.title and first and first.t == "Header" and first.level == 1 then
    meta.title = first.content
    doc.blocks:remove(1)
  end
  if #doc.blocks == 0 and not (meta.title or meta.subtitle or meta.author or meta.date) then
    error("Developer Docs 没有可排版内容")
  end
  if meta.title then meta["developer-title"] = plain(meta.title) end
  if meta.subtitle then meta["developer-subtitle"] = plain(meta.subtitle) end
  if meta["short-title"] then meta["developer-short-title"] = plain(meta["short-title"]) end
  if meta["document-kind"] then meta["developer-kind"] = plain(meta["document-kind"]) end
  meta.title = nil
  meta.subtitle = nil
  meta["short-title"] = nil
  meta["document-kind"] = nil

  return doc:walk({
    Table = function(table)
      table.attributes["dds-number"] = table.attributes["dds-number"] or ""
      table.attributes["no-tail-joiner"] = "true"
      if not table.attributes.columns then
        local semantic = semantic_table_columns(table)
        if semantic then
          table.attributes.columns = semantic
        end
      end
      return common.table_block(table, table.attributes)
    end,
    CodeBlock = code_block,
    Div = function(div)
      local class = div.classes[1]
      local callout_kind = ({
        note = "note", info = "note",
        tip = "tip",
        caution = "caution", attention = "caution",
        warning = "warning", danger = "warning",
      })[class]
      if callout_kind then
        local title_arg = div.attributes.title and literal(div.attributes.title) or "none"
        return raw("#(components.callout)(" .. literal(callout_kind) .. ", title: " .. title_arg .. ")"
          .. common.markup(div.content) .. anchor(div.identifier))
      end
    end,
  })
end
