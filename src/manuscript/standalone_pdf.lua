-- Let long literal paths wrap without printing a discretionary hyphen.
function Code(code)
  if #code.text < 16 or not code.text:match("^[A-Za-z0-9_./:-]+$") or #code.classes > 0
      or code.identifier ~= "" or #code.attributes > 0 then
    return
  end

  local text = code.text:gsub("_", "\\_")
  return pandoc.RawInline("latex", "\\StandaloneInlineCode{" .. text .. "}")
end

-- The coverage matrix has one row-label column and many narrow status columns.
function Table(matrix)
  local columns = #matrix.colspecs
  local row = matrix.head.rows[1]
  if columns < 25 or #matrix.head.rows ~= 1 or #row.cells ~= columns
      or pandoc.utils.stringify(row.cells[1].contents) ~= "Section" then
    return
  end

  for index = 2, columns do
    local blocks = row.cells[index].contents
    if #blocks ~= 1 or blocks[1].tag ~= "Plain" or #blocks[1].content ~= 1
        or blocks[1].content[1].tag ~= "Str" then
      return
    end
  end

  local colspecs = matrix.colspecs
  colspecs[1][2] = 0.22
  for index = 2, columns do
    colspecs[index][2] = 0.78 / (columns - 1)
    local inlines = row.cells[index].contents[1].content
    inlines:insert(1, pandoc.RawInline("latex", "\\rotatebox{90}{"))
    inlines:insert(pandoc.RawInline("latex", "}"))
  end
  matrix.colspecs = colspecs

  return {
    pandoc.RawBlock("latex", "\\begingroup\n\\setlength{\\tabcolsep}{1pt}"),
    matrix,
    pandoc.RawBlock("latex", "\\endgroup"),
  }
end

-- Pandoc drops raw TeX when it derives bookmarks and figure descriptions.
local function preserve_text(block)
  return block, false
end

return {{
  traverse = "topdown",
  Header = preserve_text,
  Figure = preserve_text,
  Code = Code,
  Table = Table,
}}
