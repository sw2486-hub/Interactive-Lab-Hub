"""ChromaKeys | INFO 5345 Final Project

Bowei Huang, Shenye Wang, and Yilin Wu

This Raspberry Pi program runs the interactive Christmas tree.
1. Place Santa near the APDS-9960 proximity sensor to start a round.
2. Play the four ornament notes in the order shown on the OLED.
   Each press plays its note. Correct ornaments stay lit, and the OLED
   gives feedback. A wrong note leaves the player's progress intact.
3. Center the joystick and then push it up to raise the star.
   The program plays Jingle Bells when the star reaches the top.
4. Remove Santa to stop the sound, clear the lights, and lower the star.
   The screen returns to its waiting message for the next player.

The rotary encoder controls the game volume. The four notes and the
Jingle Bells finale are synthesized in Python, so no audio files are needed.

Run from the project directory on the Pi with the existing virtual environment.
Use the servo channel and angles calibrated for your assembly. This example uses
channel 0, a 0-degree home position, and a 180-degree top position.

    .venv/bin/python -u chromakeys_final.py --servo-channel 0 --home 0 --top 180 --near 50 --far 45 --encoder seesaw

Use --help for options. Use --audio-test, --servo-test, --proximity-test,
or --oled-test to test individual components.
"""

import argparse
from array import array
from contextlib import ExitStack
from math import pi, sin
from random import sample
from time import monotonic, sleep
from types import SimpleNamespace


ORNAMENTS = (0x6F, 0x6E, 0x6D, 0x6C)
NOTES = {"C": 261.63, "D": 293.66, "E": 329.63, "F": 349.23,
         "G": 392.00, "B": 493.88}
ORNAMENT_NOTES = ("C", "D", "E", "F")
NOTE_LABELS = ("DO", "RE", "MI", "FA")
NOTE_SECONDS = 3.0
ORNAMENT_PARTIALS = (0.75, 0.20, 0.05)
FINALE_PEAK = 31000
HOME_STEP = 4
HOME_INTERVAL = 0.02
OLED_ADDRESS = 0x3C
WRONG_FLASH_SECONDS = 0.20
SAMPLE_RATE = 44100
LOOP_SECONDS = 0.04
STABLE_SECONDS = 0.25
SERVO_MIN_MS = 0.7
SERVO_MAX_MS = 2.3
STAR_STEP = 2
TOP_SETTLE_SECONDS = 0.45
JOYSTICK_CENTER = 512
JOYSTICK_DEAD_ZONE = 140

# The opening phrase of the Jingle Bells chorus, transposed to C.
JINGLE_BELLS = (
    ("E", 1), ("E", 1), ("E", 2), ("E", 1), ("E", 1), ("E", 2),
    ("E", 1), ("G", 1), ("C", 1.5), ("D", 0.5), ("E", 3),
    ("F", 1), ("F", 1), ("F", 1.5), ("F", 0.5), ("F", 1),
    ("E", 1), ("E", 1), ("E", 0.5), ("E", 0.5),
    ("E", 1), ("D", 1), ("D", 1), ("E", 1), ("D", 2), ("G", 2),
)


def samples(frequency, duration, partials=(1,), amplitude=11500):
    count = round(SAMPLE_RATE * duration)
    step = 2 * pi * frequency / SAMPLE_RATE
    result = array("h")
    for index in range(count):
        phase = step * index
        wave = sum(weight * sin(harmonic * phase)
                   for harmonic, weight in enumerate(partials, start=1))
        envelope = min(1, index / 350, (count - index - 1) / 1600)
        result.append(int(amplitude * wave * envelope))
    return result


def make_sounds(mixer):
    tones = [
        mixer.Sound(buffer=samples(2 * NOTES[note], NOTE_SECONDS, ORNAMENT_PARTIALS,
                                   amplitude=18000).tobytes())
        for note in ORNAMENT_NOTES
    ]
    return tones, make_melody(mixer)


def make_melody(mixer):
    melody = array("h")
    for note, beats in JINGLE_BELLS:
        duration = 0.31 * beats
        sound = samples(2 * NOTES[note], duration - 0.035, ORNAMENT_PARTIALS)
        melody.extend(sound)
        melody.extend([0] * (round(duration * SAMPLE_RATE) - len(sound)))

    gain = FINALE_PEAK / max(map(abs, melody))
    normalized = array("h", (round(value * gain) for value in melody))
    return mixer.Sound(buffer=normalized.tobytes())


class ChristmasDisplay:
    """128x32 OLED with a tree, four-note progress, and live volume."""

    def __init__(self, oled):
        from PIL import Image, ImageDraw, ImageFont

        self.oled = oled
        self.image = Image.new("1", (128, 32))
        self.draw = ImageDraw.Draw(self.image)
        self.font = ImageFont.load_default()
        self.volume = 65
        self.frame = None

    def write(self, x, y, text, fill=1, centered=False):
        left, top, right, _ = self.font.getbbox(text)
        if centered:
            x -= (right - left) // 2
        self.draw.text((x - left, y - top), text, font=self.font, fill=fill)

    def show(self, title, hint, sequence=(), progress=0):
        frame = (title, hint, sequence, progress)
        if frame != self.frame:
            self.frame = frame
            self.render()

    def set_volume(self, percent):
        if percent != self.volume:
            self.volume = percent
            if self.frame is not None:
                self.render()

    def render(self):
        title, hint, sequence, progress = self.frame
        self.draw.rectangle((0, 0, 127, 31), fill=0)
        self.draw.polygon(((5, 0), (1, 6), (9, 6)), fill=1)
        self.draw.line((5, 6, 5, 8), fill=1)
        self.write(12, 0, title)
        self.write(102, 0, f"{self.volume:3d}%")
        if sequence:
            for index, note in enumerate(sequence):
                x = 2 + 31 * index
                done = index < progress
                self.draw.rounded_rectangle((x, 9, x + 29, 20), radius=2,
                                            outline=1 if index <= progress else 0,
                                            fill=1 if done else 0)
                self.write(x + 15, 11, NOTE_LABELS[note], fill=0 if done else 1,
                           centered=True)
                if index == progress:
                    self.draw.line((x + 11, 19, x + 18, 19), fill=1)
        else:
            for x in (22, 64, 106):
                self.draw.line((x - 3, 15, x + 3, 15), fill=1)
                self.draw.line((x, 12, x, 18), fill=1)
                self.draw.point(((x - 2, 13), (x + 2, 13), (x - 2, 17), (x + 2, 17)),
                                fill=1)
        self.write(64, 21, hint, centered=True)
        self.oled.image(self.image)
        self.oled.show()


class VolumeControl:
    def __init__(self, read_position, tones, melody, display):
        self.read_position = read_position
        self.tones = tones
        self.melody = melody
        self.display = display
        self.percent = 65
        self.previous = read_position() if read_position is not None else None
        self.apply()

    def apply(self):
        level = self.percent / 100
        for sound in self.tones:
            sound.set_volume(level)
        if self.melody is not None:
            self.melody.set_volume(level)
        self.display.set_volume(self.percent)

    def poll(self):
        if self.read_position is None:
            return
        reading = self.read_position()
        change = reading - self.previous
        self.previous = reading
        if change:
            percent = max(0, min(100, self.percent + 5 * change))
            if percent != self.percent:
                self.percent = percent
                self.apply()


def wait_for_proximity(sensor, matches, volume):
    """Wait until the raw proximity is in the target range continuously."""
    since = None
    while True:
        volume.poll()
        reading = sensor.proximity
        now = monotonic()
        if not matches(reading):
            since = None
        elif since is None:
            since = now
        elif now - since >= STABLE_SECONDS:
            return reading
        sleep(LOOP_SECONDS)


def play_challenge(buttons, tones, note_channel, brightness, display, poll_round):
    sequence = tuple(sample(range(len(buttons)), k=len(buttons)))
    print("Challenge:", " ".join(NOTE_LABELS[note] for note in sequence), flush=True)
    display.show("SANTA'S TUNE", "Play the notes", sequence)
    progress = 0
    solved = set()
    flash_until = {}
    previous = [button.is_button_pressed() for button in buttons]

    while progress < len(sequence):
        poll_round()
        now = monotonic()
        for index, deadline in list(flash_until.items()):
            if now >= deadline:
                buttons[index].LED_off()
                del flash_until[index]

        for index, button in enumerate(buttons):
            pressed = button.is_button_pressed()
            new_press = pressed and not previous[index]
            previous[index] = pressed
            if not new_press:
                continue

            note_channel.play(tones[index])
            button.LED_on(brightness)
            if index == sequence[progress]:
                solved.add(index)
                flash_until.pop(index, None)
                progress += 1
                complete = progress == len(sequence)
                hint = "Perfect! Lift star" if complete else f"Correct! {progress}/{len(sequence)}"
                display.show("SANTA'S TUNE", hint, sequence, progress)
                print(f"{NOTE_LABELS[index]} correct ({progress}/{len(sequence)}).", flush=True)
                if complete:
                    return
            else:
                if index not in solved:
                    flash_until[index] = now + WRONG_FLASH_SECONDS
                display.show("SANTA'S TUNE", f"{NOTE_LABELS[index]}? Try again", sequence, progress)
                print(f"{NOTE_LABELS[index]} was not the next note. Try again.", flush=True)
        sleep(LOOP_SECONDS)


def raise_star(joystick, move_servo, args, top_switch):
    position = args.home
    top_direction = 1 if args.top > args.home else -1
    low, high = sorted((args.home, args.top))
    centered = False
    top_since = None

    if top_switch is not None and top_switch.is_pressed:
        raise RuntimeError("Top switch is already pressed at the home position.")
    print("All lights on. Center the joystick, then move it up to raise the star.", flush=True)

    while True:
        vertical = joystick.get_vertical()
        if not 0 <= vertical <= 1023:
            raise RuntimeError(f"Invalid joystick reading: {vertical}")
        offset = vertical - JOYSTICK_CENTER
        if args.invert_joystick:
            offset = -offset
        if abs(offset) <= JOYSTICK_DEAD_ZONE:
            centered = True
        elif centered and not (top_switch is not None and top_switch.is_pressed
                               and offset > 0):
            direction = 1 if offset > 0 else -1
            target = max(low, min(high, position + direction * top_direction * STAR_STEP))
            if target != position:
                move_servo(target)
                position = target

        at_top = top_switch.is_pressed if top_switch is not None else position == args.top
        now = monotonic()
        if not at_top:
            top_since = None
        elif top_since is None:
            top_since = now
        elif now - top_since >= TOP_SETTLE_SECONDS:
            return
        sleep(LOOP_SECONDS)


class RoundReset(Exception):
    """The player removed Santa and ended the current round."""


def run_rounds(sensor, buttons, joystick, move_servo, mixer, args, top_switch,
               display, read_encoder):
    tones, jingle_bells = make_sounds(mixer)
    music_channel, note_channel = mixer.Channel(0), mixer.Channel(1)
    volume = VolumeControl(read_encoder, tones, jingle_bells, display)
    position = args.home
    far_since = None

    def move_star(angle):
        nonlocal position
        move_servo(angle)
        position = angle

    def poll_round():
        nonlocal far_since
        volume.poll()
        reading = sensor.proximity
        now = monotonic()
        if reading > args.far:
            far_since = None
        elif far_since is None:
            far_since = now
        elif now - far_since >= STABLE_SECONDS:
            print(f"Santa removed ({reading}). Resetting.", flush=True)
            raise RoundReset

    def read_round_joystick():
        poll_round()
        return joystick.get_vertical()

    round_joystick = SimpleNamespace(get_vertical=read_round_joystick)
    move_star(args.home)
    sleep(TOP_SETTLE_SECONDS)
    while True:
        display.show("CHROMAKEYS", "Place Santa here")
        print("Place Santa near the APDS-9960 sensor.", flush=True)
        reading = wait_for_proximity(sensor, lambda value: value >= args.near, volume)
        print(f"Santa detected ({reading}).", flush=True)
        far_since = None

        try:
            play_challenge(buttons, tones, note_channel, args.brightness, display, poll_round)
            display.show("STAR LIFT", "Perfect! Push up")
            raise_star(round_joystick, move_star, args, top_switch)

            # Keep the final note clear if the star has a short travel.
            while note_channel.get_busy():
                poll_round()
                sleep(LOOP_SECONDS)
            poll_round()
            display.show("MERRY XMAS", "Jingle Bells!")
            print("Star at the top. Playing Jingle Bells!", flush=True)
            music_channel.play(jingle_bells)
            while music_channel.get_busy():
                poll_round()
                sleep(LOOP_SECONDS)

            display.show("MERRY XMAS", "Remove Santa to reset")
            print("Remove Santa to reset.", flush=True)
            while True:
                poll_round()
                sleep(LOOP_SECONDS)
        except RoundReset:
            note_channel.stop()
            music_channel.stop()
            for button in buttons:
                button.LED_off()
            display.show("CHROMAKEYS", "Resetting...")
            while position != args.home:
                difference = args.home - position
                step = max(-HOME_STEP, min(HOME_STEP, difference))
                move_star(position + step)
                volume.poll()
                sleep(HOME_INTERVAL)


def open_encoder(stack, i2c, args):
    read_position = None
    if args.encoder_pins is not None:
        from gpiozero import RotaryEncoder

        encoder = stack.enter_context(RotaryEncoder(*args.encoder_pins, max_steps=0))
        read_position = lambda: encoder.steps
    elif args.encoder == "seesaw":
        from adafruit_seesaw.rotaryio import IncrementalEncoder
        from adafruit_seesaw.seesaw import Seesaw

        encoder = IncrementalEncoder(Seesaw(i2c, addr=0x36))
        read_position = lambda: -encoder.position
    elif args.encoder == "twist":
        from qwiic_twist import QwiicTwist

        encoder = QwiicTwist()
        if not encoder.begin():
            raise RuntimeError("Qwiic Twist not found at 0x3F.")
        read_position = lambda: encoder.count

    if args.invert_volume and read_position is not None:
        return lambda: -read_position()
    return read_position


def open_servo(channel):
    from pi_servo_hat import PiServoHat

    servo = PiServoHat()
    servo.restart()
    if not servo.set_pulse_time(SERVO_MIN_MS, SERVO_MAX_MS):
        raise RuntimeError("Could not set the servo pulse range.")
    return lambda angle: servo.move_servo_position(channel, angle, 180)


def run(args):
    with ExitStack() as stack:
        if args.audio_test:
            from pygame import mixer

            mixer.init(frequency=SAMPLE_RATE, size=-16, channels=1, buffer=512)
            stack.callback(mixer.quit)
            print("Playing Jingle Bells at 100% program volume.")
            channel = mixer.Channel(0)
            channel.play(make_melody(mixer))
            while channel.get_busy():
                sleep(LOOP_SECONDS)
            return

        if args.servo_test:
            move_servo = open_servo(args.servo_channel)
            print("Remove the arm before sweeping. Start near 90 degrees.")
            while True:
                value = input("Servo command angle [0-180], or q: ").strip()
                if value.lower() == "q":
                    return
                try:
                    angle = servo_angle(value)
                except argparse.ArgumentTypeError as error:
                    print(error)
                    continue
                move_servo(angle)

        import board

        i2c = board.I2C()
        stack.callback(i2c.deinit)
        if not args.proximity_test:
            from adafruit_ssd1306 import SSD1306_I2C

            display = ChristmasDisplay(SSD1306_I2C(128, 32, i2c, addr=OLED_ADDRESS))
            display.show("CHROMAKEYS", "Starting up...")
            read_encoder = open_encoder(stack, i2c, args)
            if args.oled_test:
                display.show("SANTA'S TUNE", "OLED test", (0, 2, 3, 1), 1)
                volume = VolumeControl(read_encoder, (), None, display)
                while True:
                    volume.poll()
                    sleep(LOOP_SECONDS)

        from adafruit_apds9960.apds9960 import APDS9960

        sensor = APDS9960(i2c)
        sensor.enable_proximity = True
        if args.proximity_test:
            print("Compare the readings with and without Santa. Ctrl+C to stop.")
            while True:
                print(f"Proximity: {sensor.proximity}", flush=True)
                sleep(0.25)

        from pygame import mixer
        from qwiic_button import QwiicButton
        from qwiic_joystick import QwiicJoystick

        buttons = []
        for address in ORNAMENTS:
            button = QwiicButton(address)
            if not button.begin():
                raise RuntimeError(f"Qwiic button {address:#04x} not found.")
            stack.callback(button.LED_off)
            button.LED_off()
            buttons.append(button)

        joystick = QwiicJoystick()
        if not joystick.begin():
            raise RuntimeError("Qwiic joystick not found at its default address (0x20).")

        top_switch = None
        if args.top_switch_pin is not None:
            from gpiozero import Button

            top_switch = stack.enter_context(
                Button(args.top_switch_pin, pull_up=True, bounce_time=0.04)
            )
        else:
            print("Top arrival is estimated from the calibrated angle and settling time.")

        mixer.init(frequency=SAMPLE_RATE, size=-16, channels=1, buffer=512)
        stack.callback(mixer.quit)
        move_servo = open_servo(args.servo_channel)
        run_rounds(sensor, buttons, joystick, move_servo, mixer, args, top_switch,
                   display, read_encoder)


def servo_angle(value):
    try:
        angle = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("Enter an integer from 0 to 180.") from error
    if not 0 <= angle <= 180:
        raise argparse.ArgumentTypeError("Enter an integer from 0 to 180.")
    return angle


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    tests = parser.add_mutually_exclusive_group()
    tests.add_argument("--proximity-test", action="store_true", help="Print raw APDS-9960 proximity")
    tests.add_argument("--servo-test", action="store_true", help="Enter angles to calibrate the servo")
    tests.add_argument("--oled-test", action="store_true", help="Preview the OLED and optional encoder")
    tests.add_argument("--audio-test", action="store_true", help="Play Jingle Bells at full volume")
    parser.add_argument("--home", type=servo_angle, help="Calibrated hidden-star command angle")
    parser.add_argument("--top", type=servo_angle, help="Calibrated raised-star command angle")
    parser.add_argument("--near", type=int, default=60, help="Raw proximity threshold to start a round")
    parser.add_argument("--far", type=int, help="Raw threshold to reset (default: near minus 15)")
    parser.add_argument("--servo-channel", type=int, choices=range(16), default=0)
    parser.add_argument("--brightness", type=int, choices=range(1, 256), default=255, metavar="1-255")
    parser.add_argument("--invert-joystick", action="store_true", help="Flip the joystick Y direction")
    parser.add_argument("--top-switch-pin", type=int, metavar="BCM",
                        help="Optional normally-open top limit switch to GPIO and ground")
    encoders = parser.add_mutually_exclusive_group()
    encoders.add_argument("--encoder", choices=("seesaw", "twist"), help="I2C rotary encoder type")
    encoders.add_argument("--encoder-pins", nargs=2, type=int, metavar=("BCM_A", "BCM_B"),
                          help="GPIO inputs for a mechanical rotary encoder")
    parser.add_argument("--invert-volume", action="store_true", help="Flip the volume knob direction")
    args = parser.parse_args(argv)
    if args.encoder_pins is not None:
        a, b = args.encoder_pins
        if a == b or args.top_switch_pin in (a, b):
            parser.error("Use separate GPIO pins for the encoder and top switch.")
    if args.far is None:
        args.far = max(0, args.near - 15)
    if not 0 <= args.far < args.near <= 255:
        parser.error("Proximity thresholds must satisfy 0 <= --far < --near <= 255.")
    if not (args.proximity_test or args.servo_test or args.oled_test or args.audio_test):
        if args.home is None or args.top is None or args.home == args.top:
            parser.error("Provide distinct calibrated --home and --top angles.")
    return args


if __name__ == "__main__":
    try:
        run(parse_args())
    except (KeyboardInterrupt, EOFError):
        print("\nStopped.")
    except (ImportError, OSError, RuntimeError) as error:
        raise SystemExit(f"ChromaKeys: {error}") from error
