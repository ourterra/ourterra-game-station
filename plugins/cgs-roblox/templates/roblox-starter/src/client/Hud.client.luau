--!strict
-- Shows the clock, the result and this player's gems. No game logic here.
local Players = game:GetService("Players")
local Workspace = game:GetService("Workspace")

local player = Players.LocalPlayer

local gui = Instance.new("ScreenGui")
gui.Name = "Hud"
gui.ResetOnSpawn = false

local label = Instance.new("TextLabel")
label.AnchorPoint = Vector2.new(0.5, 0)
label.Position = UDim2.new(0.5, 0, 0, 8)
label.Size = UDim2.new(0.6, 0, 0, 40)
label.BackgroundColor3 = Color3.fromRGB(12, 22, 32)
label.BackgroundTransparency = 0.35
label.TextColor3 = Color3.fromRGB(232, 241, 255)
label.Font = Enum.Font.GothamBold
label.TextScaled = true
label.Parent = gui

local limit = Instance.new("UITextSizeConstraint")
limit.MaxTextSize = 22
limit.Parent = label

gui.Parent = player:WaitForChild("PlayerGui")

local gems = player:WaitForChild("leaderstats"):WaitForChild("Gems") :: IntValue

local function refresh()
	local result = Workspace:GetAttribute("Result")
	if typeof(result) == "string" and result ~= "" then
		label.Text = result
	else
		label.Text = `Time {Workspace:GetAttribute("TimeLeft") or "-"}    Gems {gems.Value}`
	end
end

gems.Changed:Connect(refresh)
Workspace:GetAttributeChangedSignal("TimeLeft"):Connect(refresh)
Workspace:GetAttributeChangedSignal("Result"):Connect(refresh)
refresh()
