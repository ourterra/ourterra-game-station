// Gem Run: collect as many gems as you can before the time runs out.
//
//	go run .
//	go run . -autoplay -frames 600 -screenshot shot.png   # self-test
package main

import (
	"bytes"
	"flag"
	"fmt"
	"image"
	"image/color"
	"image/png"
	"log"
	"math"
	"os"

	"github.com/hajimehoshi/ebiten/v2"
	"github.com/hajimehoshi/ebiten/v2/inpututil"
	"github.com/hajimehoshi/ebiten/v2/text/v2"
	"github.com/hajimehoshi/ebiten/v2/vector"
	"golang.org/x/image/font/gofont/goregular"

	"gemrun/game"
)

var (
	background = color.RGBA{23, 28, 41, 255}
	gemColour  = color.RGBA{255, 204, 64, 255}
	heroColour = color.RGBA{89, 191, 255, 255}
)

// App connects the rules to input and drawing.
type App struct {
	round    *game.Round
	face     *text.GoTextFace
	autoplay bool
	frames   int // stop after this many ticks; 0 plays normally
	shotPath string
	tick     int
	shotDone bool
	touches  []ebiten.TouchID
	gamepads []ebiten.GamepadID
}

// pointer is the first finger or the held mouse button, in arena coordinates.
func (a *App) pointer() (float64, float64, bool) {
	a.touches = ebiten.AppendTouchIDs(a.touches[:0])
	if len(a.touches) > 0 {
		x, y := ebiten.TouchPosition(a.touches[0])
		return float64(x), float64(y), true
	}
	if ebiten.IsMouseButtonPressed(ebiten.MouseButtonLeft) {
		x, y := ebiten.CursorPosition()
		return float64(x), float64(y), true
	}
	return 0, 0, false
}

// intent reads keyboard, gamepad and pointer into one direction.
func (a *App) intent() (dx, dy float64) {
	if a.autoplay {
		return a.round.Autopilot()
	}
	if ebiten.IsKeyPressed(ebiten.KeyArrowRight) || ebiten.IsKeyPressed(ebiten.KeyD) {
		dx++
	}
	if ebiten.IsKeyPressed(ebiten.KeyArrowLeft) || ebiten.IsKeyPressed(ebiten.KeyA) {
		dx--
	}
	if ebiten.IsKeyPressed(ebiten.KeyArrowDown) || ebiten.IsKeyPressed(ebiten.KeyS) {
		dy++
	}
	if ebiten.IsKeyPressed(ebiten.KeyArrowUp) || ebiten.IsKeyPressed(ebiten.KeyW) {
		dy--
	}
	a.gamepads = ebiten.AppendGamepadIDs(a.gamepads[:0])
	for _, id := range a.gamepads {
		if !ebiten.IsStandardGamepadLayoutAvailable(id) {
			continue
		}
		x := ebiten.StandardGamepadAxisValue(id, ebiten.StandardGamepadAxisLeftStickHorizontal)
		y := ebiten.StandardGamepadAxisValue(id, ebiten.StandardGamepadAxisLeftStickVertical)
		if x*x+y*y > 0.04 { // dead zone
			dx, dy = dx+x, dy+y
		}
	}
	if x, y, held := a.pointer(); held {
		ox, oy := x-a.round.Player.X, y-a.round.Player.Y
		if d := math.Hypot(ox, oy); d > 8 {
			dx, dy = ox/d, oy/d
		}
	}
	return dx, dy
}

func (a *App) restartPressed() bool {
	if inpututil.IsKeyJustPressed(ebiten.KeyEnter) || inpututil.IsKeyJustPressed(ebiten.KeyR) ||
		inpututil.IsMouseButtonJustPressed(ebiten.MouseButtonLeft) ||
		len(inpututil.AppendJustPressedTouchIDs(nil)) > 0 {
		return true
	}
	a.gamepads = ebiten.AppendGamepadIDs(a.gamepads[:0])
	for _, id := range a.gamepads {
		if inpututil.IsStandardGamepadButtonJustPressed(id, ebiten.StandardGamepadButtonRightBottom) {
			return true
		}
	}
	return false
}

// Update runs 60 times a second on every screen, so the rules get a fixed step.
func (a *App) Update() error {
	if a.frames > 0 && a.tick >= a.frames && (a.shotPath == "" || a.shotDone) {
		fmt.Printf("GEMRUN done: score %d, frames %d\n", a.round.Score, a.tick)
		return ebiten.Termination
	}
	if a.round.Finished() {
		if a.restartPressed() {
			a.round.Restart()
		}
	} else {
		dx, dy := a.intent()
		a.round.Step(1.0/float64(ebiten.TPS()), dx, dy)
	}
	a.tick++
	publish(a.round) // window.__game in the browser build
	return nil
}

// Draw paints one frame.
func (a *App) Draw(screen *ebiten.Image) {
	screen.Fill(background)
	c := a.round.Config
	for _, gem := range a.round.Gems {
		square(screen, gem, c.GemSize, gemColour)
	}
	square(screen, a.round.Player, c.PlayerSize, heroColour)

	label := fmt.Sprintf("Gems %d   Time %d", a.round.Score, int(math.Ceil(a.round.TimeLeft)))
	if a.round.Finished() {
		label = fmt.Sprintf("Time! You got %d gems. Enter, tap or A to play again.", a.round.Score)
	}
	options := &text.DrawOptions{}
	options.GeoM.Translate(c.Width/2, 12)
	options.PrimaryAlign = text.AlignCenter
	text.Draw(screen, label, a.face, options)

	if a.shotPath != "" && a.frames > 0 && a.tick >= a.frames && !a.shotDone {
		if err := save(screen, a.shotPath); err != nil {
			log.Print(err)
		}
		a.shotDone = true
	}
}

// Layout keeps an 800x600 picture; Ebitengine scales and centres it in any window or phone.
func (a *App) Layout(int, int) (int, int) {
	return int(a.round.Config.Width), int(a.round.Config.Height)
}

func square(screen *ebiten.Image, centre game.Point, size float64, colour color.Color) {
	vector.FillRect(screen, float32(centre.X-size/2), float32(centre.Y-size/2),
		float32(size), float32(size), colour, false)
}

func save(screen *ebiten.Image, path string) error {
	bounds := screen.Bounds()
	picture := image.NewRGBA(image.Rect(0, 0, bounds.Dx(), bounds.Dy()))
	screen.ReadPixels(picture.Pix)
	file, err := os.Create(path)
	if err != nil {
		return err
	}
	if err := png.Encode(file, picture); err != nil {
		file.Close()
		return err
	}
	return file.Close()
}

func main() {
	autoplay := flag.Bool("autoplay", false, "play by itself")
	frames := flag.Int("frames", 0, "stop after this many ticks (self-test)")
	shot := flag.String("screenshot", "", "write the last frame to this PNG file (with -frames)")
	flag.Parse()

	source, err := text.NewGoTextFaceSource(bytes.NewReader(goregular.TTF))
	if err != nil {
		log.Fatal(err)
	}
	app := &App{
		round:    game.NewRound(game.DefaultConfig()),
		face:     &text.GoTextFace{Source: source, Size: 22},
		autoplay: *autoplay,
		frames:   *frames,
		shotPath: *shot,
	}
	ebiten.SetWindowSize(800, 600)
	ebiten.SetWindowTitle("Gem Run")
	ebiten.SetWindowResizingMode(ebiten.WindowResizingModeEnabled)
	if err := ebiten.RunGame(app); err != nil {
		log.Fatal(err)
	}
}
