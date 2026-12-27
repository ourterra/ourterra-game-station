--!strict
-- The server owns the gems, the scores and the clock. Clients only display them.
local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Rules = require(ReplicatedStorage.Shared.Rules)

type Stats = { gems: IntValue, best: IntValue }

local stats: { [Player]: Stats } = {}
local round = Rules.newRound()
local random = Random.new()

local gems = Instance.new("Folder")
gems.Name = "Gems"
gems.Parent = Workspace

-- Best scores survive between visits. In Studio this needs a published place and
-- Game Settings > Security > Enable Studio Access to API Services.
local bestStore: DataStore? = nil
do
	local ok, result = pcall(function()
		return DataStoreService:GetDataStore("BestScore_v1")
	end)
	if ok then
		bestStore = result
	else
		warn(`Best scores are not saved: {result}`)
	end
end

local function loadBest(player: Player): number
	local store = bestStore
	if not store then
		return 0
	end
	local ok, value = pcall(function()
		return store:GetAsync(tostring(player.UserId))
	end)
	if not ok then
		warn(`Could not load the best score of {player.Name}: {value}`)
		return 0
	end
	return if typeof(value) == "number" then value else 0
end

-- UpdateAsync keeps the higher number, so a failed load can never lower a saved score.
local function saveBest(player: Player)
	local store = bestStore
	local own = stats[player]
	if not store or not own or own.best.Value == 0 then
		return
	end
	local score = own.best.Value
	local ok, message = pcall(function()
		store:UpdateAsync(tostring(player.UserId), function(old: any)
			return math.max(if typeof(old) == "number" then old else 0, score)
		end)
	end)
	if not ok then
		warn(`Could not save the best score of {player.Name}: {message}`)
	end
end

local function addStat(folder: Folder, name: string): IntValue
	local value = Instance.new("IntValue")
	value.Name = name
	value.Parent = folder
	return value
end

local function onJoin(player: Player)
	local folder = Instance.new("Folder")
	folder.Name = "leaderstats" -- this name shows the values on Roblox's player list
	local own = { gems = addStat(folder, "Gems"), best = addStat(folder, "Best") }
	stats[player] = own
	folder.Parent = player
	-- Load first: the player can collect gems while this waits for the data store.
	local saved = loadBest(player)
	own.best.Value = math.max(own.best.Value, saved)
end

local function onLeave(player: Player)
	saveBest(player)
	stats[player] = nil
end

local function spawnGem()
	local x, z = Rules.spot(random:NextNumber(), random:NextNumber())
	local gem = Instance.new("Part")
	gem.Name = "Gem"
	gem.Shape = Enum.PartType.Ball
	gem.Size = Vector3.new(2.5, 2.5, 2.5)
	gem.Position = Vector3.new(x, 2, z)
	gem.Anchored = true
	gem.CanCollide = false
	gem.Material = Enum.Material.Neon
	gem.Color = Color3.fromRGB(90, 220, 255)
	gem.Parent = gems

	local taken = false
	gem.Touched:Connect(function(part: BasePart)
		if taken or round.timeLeft <= 0 then
			return
		end
		local character = part:FindFirstAncestorOfClass("Model")
		if not character then
			return
		end
		local player = Players:GetPlayerFromCharacter(character)
		local humanoid = character:FindFirstChildOfClass("Humanoid")
		local own = if player then stats[player] else nil
		if not player or not own or not humanoid or humanoid.Health <= 0 then
			return
		end
		taken = true
		own.gems.Value = Rules.collect(round, player.UserId, 1)
		own.best.Value = math.max(own.best.Value, own.gems.Value)
		gem:Destroy()
		task.delay(1, spawnGem)
	end)
end

local function newRound()
	round = Rules.newRound()
	for _, own in stats do
		own.gems.Value = 0
	end
	Workspace:SetAttribute("Result", "")
end

local function endRound()
	local winner = Rules.winner(round)
	local player = if winner then Players:GetPlayerByUserId(winner) else nil
	Workspace:SetAttribute("Result", if player then `{player.DisplayName} wins the round!` else "No single winner")
	task.delay(Rules.BREAK_SECONDS, newRound)
end

Players.PlayerAdded:Connect(onJoin)
Players.PlayerRemoving:Connect(onLeave)
for _, player in Players:GetPlayers() do
	task.spawn(onJoin, player) -- players who joined before this script ran
end

game:BindToClose(function()
	local pending = 0
	for _, player in Players:GetPlayers() do
		pending += 1
		task.spawn(function()
			saveBest(player)
			pending -= 1
		end)
	end
	while pending > 0 do
		task.wait()
	end
end)

newRound()
for _ = 1, Rules.GEMS do
	spawnGem()
end

RunService.Heartbeat:Connect(function(dt: number)
	if Rules.tick(round, dt) then
		endRound()
	end
	Workspace:SetAttribute("TimeLeft", math.ceil(round.timeLeft))
end)
