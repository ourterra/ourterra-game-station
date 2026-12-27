-- Compiles every Lua file listed in the file given as the first argument, with LÖVE's own
-- LuaJIT, and prints one "OGS_SYNTAX:" line per error. Used by check_project.py.
function love.load(arguments)
  local failed = 0
  for path in io.lines(arguments[1]) do
    local chunk, message = loadfile(path)
    if not chunk then
      failed = failed + 1
      print("OGS_SYNTAX:" .. message)
    end
  end
  print("OGS_SYNTAX_DONE:" .. failed)
  love.event.quit(failed == 0 and 0 or 1)
end
