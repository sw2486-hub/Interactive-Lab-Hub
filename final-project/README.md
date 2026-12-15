# ChromaKeys — Interactive Christmas Music Tree

**Team:** Visual Piano Team  
**Members:** 

Yilin Wu (`yw2895`) https://github.com/yw2895-ship-it/Interactive-Lab-Hub/blob/Fall2026/final-project/README.md

Bowei Huang (`bh654`) https://github.com/bh654-dev/Interactive-Lab-Hub/blob/Fall2026/final-project/README.md

Shenye Wang (`sw2486`) https://github.com/sw2486-hub/Interactive-Lab-Hub/blob/Fall2026/final-project/README.md

ChromaKeys is a tabletop interactive Christmas tree that turns a short musical-memory activity into a physical holiday installation. A user places a small 3D-printed Santa on the base to activate the system, follows a four-note sequence using illuminated ornament buttons, and then moves a star with a joystick. Completing the sequence and positioning the star correctly unlocks a full Christmas song.

This repository contains the project plan, code prototypes, laser-cut patterns, 3D-print files, fabrication notes, and the final video checklist needed to reproduce the project.

<img width="825" height="1006" alt="5653295538e3d4bc43274e1d0c570eae" src="https://github.com/user-attachments/assets/bb8b591b-ffbb-499d-9b18-4adf8660c607" />


## Interaction Storyboard

<img width="1536" height="1024" alt="storyboard" src="https://github.com/user-attachments/assets/fbd74d7e-46ed-4a1e-b928-bec818f71cf2" />


## Final interaction

1. The OLED asks the user to place Santa on the marked area.
2. The APDS-9960 proximity sensor detects Santa and starts the experience.
3. The four ornament-button lights flash for three seconds.
4. The OLED displays a four-button sequence, such as `4 → 2 → 3 → 1`.
5. The user repeats the sequence using four physical buttons. Each button represents one musical note: Do, Re, Mi, or Fa.
6. A correct button remains illuminated and advances the sequence. Incorrect input asks the user to try again.
7. After all four notes are correct, the OLED asks the user to move the star.
8. The SparkFun Qwiic Joystick controls a micro servo that moves the star.
9. When the star reaches the target position, the OLED displays `Complete!` and the speaker plays the full version of “Jingle Bells.”
10. The rotary encoder controls playback volume.

## 1. Updated project plan

### Big idea

The original concept connected piano notes with colors and screen graphics. After playtesting and instructor feedback, we shifted the focus away from a screen-based interface and toward a tangible, collaborative physical object. The final design combines music, memory, light, motion, and object placement in a Christmas-tree installation.

The project asks the user to interact with several physical affordances rather than watching a screen: place Santa, press illuminated ornaments, turn a volume knob, and move a mechanical star. The small OLED provides instructions but is not the main experience.

Team responsibilities and final contributions are documented in the **Team Contributions** section at the end of this README.

### How the project changed

1. **Visual piano:** The first prototype used seven keyboard keys, Pygame graphics, colors, and short notes.
2. **Browser holiday scenes:** The second prototype connected Raspberry Pi sensors to a browser interface and played three Christmas songs.
3. **Physical redesign:** Instructor feedback indicated that the experience depended too heavily on the screen. We replaced the browser as the main interaction with a laser-cut tree, illuminated ornament buttons, a removable Santa figure, a moving star, and physical audio controls.
4. **Final musical-memory experience:** The OLED became a small instruction display, while the meaningful actions happen through physical objects and controls.

### Updated timeline

| Stage | Work completed/planned |
| --- | --- |
| Week 1 | Built the first seven-note piano and Pygame color prototype. |
| Week 2 | Connected the Qwiic joystick, rotary encoder, and light/proximity sensors; tested browser-based visuals and audio. |
| Week 3 | Responded to feedback that the project was too screen-based; redesigned it as a physical Christmas music tree. |
| Week 4 | Designed and fabricated the two-layer tree, finger-jointed base, servo-driven star, OLED mount, Santa figure, and button mounts. |
| Final integration | Connect four Qwiic buttons, APDS-9960, OLED, joystick, rotary encoder, servo, LEDs, and speaker; calibrate the sequence and star target; record the final test video. |

### Parts needed

- [Raspberry Pi](docs/images/process/01-raspberry-pi-hardware-test.jpg)
- [SparkFun Qwiic Joystick](docs/images/process/09-qwiic-joystick.jpg)
- [Qwiic rotary encoder](docs/images/process/08-rotary-encoder.jpg)
- [Four SparkFun Qwiic Buttons with built-in LEDs](docs/images/process/10-qwiic-button.jpg)
- [APDS-9960 proximity/gesture/color sensor](docs/images/process/04-apds9960-sensor.jpg)
- [SparkFun Qwiic OLED display, 0.91 inch, 128 × 32](docs/images/process/03-qwiic-oled.jpg)
- [9 g micro servo](docs/images/process/05-micro-servo.jpg)
- [USB speaker](docs/images/process/07-usb-speaker.jpg)
- [Integrated Qwiic wiring test](docs/images/process/06-integrated-qwiic-bench-test.jpg)
- [3 mm sheet material for the tree, enclosure, and star](laser_cut/README.md)
- Screws, spacers, hot glue, paint, and decorative paper
- [3D-printed Santa figure](3d_printer/Santa_75mm.stl)


## 2. Functioning project

The completed project is a physical device rather than only a visual interface. Its inputs and outputs are:

| Component | Interaction/output |
| --- | --- |
| APDS-9960 | Detects placement of the Santa figure and starts the activity. |
| Four Qwiic Buttons | Accept the musical sequence; LEDs provide progress feedback. |
| OLED | Displays prompts, the note order, errors, and completion. |
| Joystick | Controls the servo-driven star. |
| Micro servo | Physically moves the star. |
| Rotary encoder | Adjusts audio volume. |
| USB speaker | Plays notes and the final Christmas song. |

The demonstration video 
https://youtube.com/shorts/kpcBLmYHt90?feature=share


### System architecture


<img width="1198" height="749" alt="截屏2026-12-14 02 18 15" src="https://github.com/user-attachments/assets/7cbb74e2-872e-4634-a844-0c3aa5857502" />



```text
Four Qwiic Buttons --------+
                           |
Qwiic OLED ----------------+
                           |
SparkFun Qwiic Joystick ---+---- Qwiic / I²C bus ----> Raspberry Pi
                           |                              |        |
Qwiic Rotary Encoder ------+                              |        |
                           |                              |        +---- GPIO control ----> Servo-driven star
APDS-9960 Proximity Sensor +                              |
                                                          +------------- USB -----------> USB speaker
```

The four Qwiic Buttons, OLED, SparkFun Qwiic Joystick, Qwiic Rotary Encoder, and APDS-9960 proximity sensor share the Qwiic/I²C connection to the Raspberry Pi. The USB speaker connects to the Raspberry Pi separately through USB. The servo-driven star also connects separately: the Raspberry Pi sends its control signal through a GPIO pin, while the servo uses a suitable 5 V power connection with a shared ground.

The Raspberry Pi runs the interaction as a state machine. The user must complete each physical stage before the next stage becomes available:

```text
WAIT_FOR_SANTA → SHOW_SEQUENCE → USER_INPUT → MOVE_STAR → COMPLETE
```

This structure prevents accidental inputs from skipping the activity and makes the OLED prompts correspond to the current physical action.

## 3. How to Run

The main program is [`chromakeys_final.py`](chromakeys_final.py).

### Hardware Setup

Connect the following components to the Raspberry Pi:

- Four SparkFun Qwiic Buttons
- SparkFun Qwiic OLED display
- SparkFun Qwiic Joystick
- Qwiic rotary encoder
- APDS-9960 proximity sensor
- Servo HAT and 9 g micro servo
- USB speaker

The servo uses an external regulated 5 V power supply. The external power supply and Raspberry Pi must share a common ground.

### Prepare the Python Environment

Open a terminal on the Raspberry Pi and enter the project folder:

```bash
cd ~/Interactive-Lab-Hub/final-project
```

Create a Python virtual environment and install the required libraries:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

### Test Individual Components

Test the USB speaker:

```bash
.venv/bin/python -u src/chromakeys_final.py --audio-test
```

Test the servo:

```bash
.venv/bin/python -u src/chromakeys_final.py --servo-test
```

Test the APDS-9960 proximity sensor:

```bash
.venv/bin/python -u src/chromakeys_final.py --proximity-test
```

Test the OLED display and input controls:

```bash
.venv/bin/python -u src/chromakeys_final.py --oled-test --encoder seesaw
```

### Run the Complete Project

```bash
.venv/bin/python -u src/chromakeys_final.py \
  --servo-channel 0 \
  --home 0 \
  --top 180 \
  --near 50 \
  --far 45 \
  --encoder seesaw
```

### Calibration Notes

- `--home` sets the servo’s starting position.
- `--top` sets the star’s final target position.
- `--near` is the proximity value used to detect the Santa figure.
- `--far` is the value used to determine when Santa has been removed.
- The `--home` and `--top` values must be different.
- Adjust these values if the star or proximity detection does not work correctly.
- The program generates the musical notes internally, so separate MP3 files are not required.
- Press `Ctrl+C` to stop the program safely.

## 4. Reflection

### What worked well

The redesign connects digital logic to visible physical feedback. Each stage has a clear object or control: Santa starts the experience, illuminated ornaments create the melody, the joystick moves the star, and the speaker provides the final reward. The small OLED supports the interaction without becoming its main focus.

### Main challenges

- Fitting Qwiic Buttons, cables, screws, and the OLED between two tree layers.
- Calibrating Santa detection for different room lighting conditions.
- Supplying stable power to the servo without resetting the Raspberry Pi.
- Preventing joystick noise from making the servo jitter.
- Keeping audio playback responsive while reading several inputs.
- Redesigning the enclosure repeatedly as component measurements changed.

### What we would improve

With more time, we would add automatic sensor calibration, smoother servo movement, clearer engraved control labels, improved cable management, and additional musical sequences. We would also conduct more playtesting with users unfamiliar with the project and use their feedback to refine the OLED instructions and physical affordances.

## 5. Final Demonstration Video

https://github.com/user-attachments/assets/8f1550ce-f9d3-4e90-ad9f-9f720b71ab6c


This video records a participant using the physical prototype. The test helped us observe whether the user could understand the OLED instructions, repeat the four-note sequence, operate the joystick, and position the star.


https://github.com/user-attachments/assets/43b26cd2-1236-4edc-8f18-1302062f3ffd


The video demonstrates the finished physical interaction, including Santa detection, the four-note memory sequence, illuminated button feedback, joystick-controlled star movement, volume control, OLED instructions, and final music playback.


## 6. What We Learned

Working with a physical device was more complicated than we initially expected. Our early prototypes focused on Pygame and a browser interface, where positions, colors, and behavior could be changed quickly in software. Once we moved to a physical Christmas tree, every interaction also depended on component dimensions, wiring space, power, mounting, and material strength. This change helped us understand why physical prototyping and repeated measurement are essential parts of interaction design.

The enclosure required much more iteration than we expected. We needed to account for the Raspberry Pi, Qwiic boards, connectors, wires, screws, spacers, OLED, joystick, rotary encoder, speaker opening, sensor placement, and the way a user reaches each control. Several laser-cut pieces had to be revised after we tested them with the real components. We learned to measure the actual hardware rather than relying only on nominal dimensions and to leave clearance for cables and assembly.

We also learned that sensor readings are strongly affected by physical placement and the surrounding environment. The APDS-9960 needed a clear view of the Santa figure and a threshold that worked under changing room conditions. The joystick required a center dead zone, and the servo needed a restricted motion range to avoid jitter and mechanical stress. Testing each component separately before combining everything made debugging much more manageable.

Another major lesson was the importance of clear instructions and immediate feedback. During development, people did not always know whether Santa had been detected, which button should be pressed next, or when the star had reached the correct position. The OLED prompts, illuminated buttons, note sounds, and completion message helped make the sequence understandable without requiring a team member to explain every step.

We are still thinking about how to balance digital information with physical interaction. Instructor feedback helped us recognize that the browser prototype depended too heavily on a screen. In the final version, the OLED provides only short instructions, while the meaningful actions happen through placing Santa, pressing ornaments, moving the joystick, turning the encoder, watching the star move, and hearing the music. The result is not perfect, but it is much closer to the tangible and exploratory experience we wanted to create.

Overall, we are satisfied with how the project developed from a visual piano into a physical Christmas music tree. The final design preserves the original relationship between music, color, and interaction while giving users a clearer physical goal and a more rewarding completion sequence.


## 7. Team Contributions

| Team member | Main contributions |
| --- | --- |
| **Yilin Wu (`yw2895`)** | Raspberry Pi integration, four-button input and musical-note logic, audio playback, hardware testing, debugging, documentation, and final presentation preparation. |
| **Bowei Huang (`bh654`)** | Interaction flow, OLED feedback, joystick and servo-controlled star integration, visual design, physical layout, testing, documentation, and final presentation preparation. |
| **Shenye Wang (`sw2486`)** | APDS-9960 sensor integration, rotary encoder and volume control, laser cutting, 3D printing, enclosure assembly, component mounting, testing, documentation, and final presentation preparation. |
| **All team members** | Project concept, redesign decisions, wiring, software–hardware integration, fabrication, playtesting, troubleshooting, final documentation, and demonstration. |

