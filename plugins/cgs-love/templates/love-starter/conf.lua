function love.conf(t)
  t.identity = "gem_run" -- save folder name
  t.version = "11.5"
  t.window.title = "Gem Run"
  t.window.width = 800
  t.window.height = 600
  t.window.resizable = true
  t.window.highdpi = true
  t.modules.physics = false
  t.modules.video = false
end
