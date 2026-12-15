# Chatterboxes

> **Restoration note:** This lab's writeup and supporting materials were recovered from [Bowei Huang’s Lab 3 archive](https://github.com/bh654-dev/Interactive-Lab-Hub/tree/315fe334acfa5180628ad4de28942d976c8ad396/Lab%203). The original collaboration credits and writeup are preserved below.


**Bowei Huang & Shenye Wang**

[![Watch the video](https://user-images.githubusercontent.com/1128669/135009222-111fe522-e6ba-46ad-b6dc-d1633d21129c.png)](https://youtu.be/LZ0VJClIlRI?si=Yy84mcyVYuVV19mn)

In this lab, we want you to design interaction with a speech-enabled device — something that listens and talks to you. This device can do anything *but* control lights (since we already did that in Lab 1). First, we want you to storyboard what you imagine the conversational interaction to be like. Then you will use wizarding techniques to elicit examples of what people might say, ask, or respond. We then want you to use the examples collected from at least two other people to inform the redesign of the device.

We will focus on **audio** as the main modality for interaction to start; these general techniques can be extended to **video**, **haptics** or other interactive mechanisms in the second part of the Lab.

A note on what you are building with. Speech interfaces are usually taught as two boxes — speech-in, speech-out — and that framing hides the part that actually determines whether an interaction works. Between listening and speaking sits the question of **whose turn it is**: when does the device decide you have finished talking, and how long does it make you wait before it answers? This lab gives you direct control over both, and we will ask you to notice what changes when you move them.

## Prep for Part 1: Get the Latest Content and Pick up Additional Parts

Please check instructions in [prep.md](prep.md) and complete the setup.

### Pick up Web Camera If You Don't Have One

Students who have not already received a web camera will receive their Webcam and at the beginning of lab. If you cannot make it to class this week, please contact the TAs to ensure you get these.

### Get the Latest Content

As always, pull updates from the class Interactive-Lab-Hub to both your Pi and your own GitHub repo.

**\[recommended\]** Option 1: On the Pi, `cd` to your `Interactive-Lab-Hub`, pull the updates from upstream (class lab-hub) and push the updates back to your own GitHub repo. You will need the *personal access token* for this.

```
pi@ixe00:~$ cd Interactive-Lab-Hub
pi@ixe00:~/Interactive-Lab-Hub $ git pull upstream Fall2026
pi@ixe00:~/Interactive-Lab-Hub $ git add .
pi@ixe00:~/Interactive-Lab-Hub $ git commit -m "get lab3 updates"
pi@ixe00:~/Interactive-Lab-Hub $ git push
```

Option 2: On your own GitHub repo, create a pull request to get updates from the class Interactive-Lab-Hub. After you have the latest updates online, go to your Pi, `cd` to your `Interactive-Lab-Hub` and use `git pull`.

---

# Part 1

## Setup

Create and activate a virtual environment for this lab:

```
pi@ixe00:~$ cd Interactive-Lab-Hub/Lab\ 3
pi@ixe00:~/Interactive-Lab-Hub/Lab 3 $ python3 -m venv .venv
pi@ixe00:~/Interactive-Lab-Hub/Lab 3 $ source .venv/bin/activate
(.venv) pi@ixe00:~/Interactive-Lab-Hub/Lab 3 $
```

Install the Python dependencies:

```
(.venv) $ pip install -r requirements.txt
```

This takes a few minutes. If you would like it to take considerably less time, [`uv`](https://docs.astral.sh/uv/) is a drop-in replacement for `pip` that is dramatically faster on the Pi:

```
(.venv) $ pip install uv && uv pip install -r requirements.txt
```

Then run the setup script, which installs the classic speech synthesizers, downloads the voice activity detection model, and pre-fetches a neural voice and a speech recognition model so you are not waiting on downloads during lab:

```
(.venv):~$ cd speech-scripts
(.venv) $ ./setup.sh
```

Check your audio devices before going further. `arecord -l` lists capture devices and `aplay -l` lists playback devices; if your webcam microphone or Bluetooth speaker does not appear, fix that first — every script below assumes the system defaults are the ones you want.

## A. Text to Speech

Your Pi can speak in several quite different ways, and the differences are audible in a way that matters for design. In `speech-scripts/` there are shell scripts for each.

### The classic engines

```
(.venv) $ cd speech-scripts

(.venv) $ sudo apt update
(.venv) $ sudo apt install -y espeak festival festvox-kallpc16k

(.venv) $ ./espeak_demo.sh
(.venv) $ ./festival_demo.sh
```

You can run these `.sh` files by typing `./filename`, and read one with `cat filename`. You can also play audio files directly with `aplay filename` — try `aplay lookdave.wav`.

These are all decades-old technology and they sound like it. `espeak-ng` is a *formant synthesizer*: it generates speech from an acoustic model of the vocal tract, which is why it sounds robotic but also why the whole thing fits in a couple of megabytes and responds instantly. `festival` is *concatenative*: they stitch together recorded fragments of a real speaker, which sounds more human but breaks audibly at the seams.

### Neural TTS with Piper

Note that the Piper command line changed in version 1.x — voices are now downloaded explicitly with `python3 -m piper.download_voices`, and you invoke it as `python3 -m piper`. Tutorials you find online may show the old `echo ... | piper --model ...` form, which no longer works. Browse the [voice samples](https://rhasspy.github.io/piper-samples) and download a different one if you'd like:

```
(.venv) $ python3 -m piper.download_voices en_US-lessac-medium
```

[Piper](https://github.com/OHF-Voice/piper1-gpl) synthesizes speech with a small neural network, runs comfortably on the Pi 5, and sounds markedly better than the above.

```
(.venv) $ ./piper_demo.sh
```

The demo script also shows `--output-raw`, which streams audio to the speaker as it is generated rather than writing a file first. Listen for the difference in how quickly speech begins. In a conversational system this gap is the thing your user experiences as responsiveness.

\*\***Write your own shell file to use your favorite of these TTS engines to have your Pi greet you by name.**\*\*
(This shell file should be saved to your own repo for this lab.)

\*\***Then answer: Is the same greeting, in these different voices, the same greeting? Describe one concrete way the voice changed what the utterance seemed to mean or who seemed to be speaking.**\*\*

## B. Speech to Text

We use [faster-whisper](https://github.com/SYSTRAN/faster-whisper), a reimplementation of OpenAI's Whisper model that runs several times faster on CPU and does not require PyTorch. All processing happens on the Pi; nothing is sent to a server.

```
(.venv) $ python transcribe.py lookdave.wav
```

The transcript is not the interesting output here — the timings are. Run it again with a larger model and compare:

```
(.venv) $ python transcribe.py lookdave.wav --model base.en
(.venv) $ python transcribe.py lookdave.wav --model small.en
#  noted that the first run may take longer because the model is downloaded, and that the HF unauthenticated-request warning is expected and not an error.
```

Available sizes, smallest first: `tiny.en`, `base.en`, `small.en`, `medium.en`. The `.en` variants are English-only and faster than their multilingual counterparts at the same size.

\*\***Record a few seconds of your own speech (`arecord -d 5 -f cd -c 1 -r 16000 test.wav`) and transcribe it with at least two model sizes. Report the real-time factor for each. At what point does the accuracy improvement stop being worth the delay, for a system that has to answer you?**\*\*

<img width="300" height="300" alt="截屏2026-09-27 晚上10 36 20" src="https://github.com/user-attachments/assets/2320a069-90e8-44f5-bff5-3cc5f8748e69" />

<img width="300" height="300" alt="截屏2026-09-27 晚上10 36 44" src="https://github.com/user-attachments/assets/5e862a23-f43a-4448-acae-916cf243aa80" />

I tested tiny.en and base.en using the same 5-second recording. Tiny.en had a real-time factor of 0.21x, but it transcribed “Lab 3” as “lap three.” Base.en had a real-time factor of 0.36x and correctly recognized “Lab 3.” I think the additional delay of base.en is worth it because it is still faster than real time and gives better accuracy.



\*\***Write your own script that verbally asks for a numerical input (a phone number, zipcode, number of pets) and records the answer the respondent provides.**\*\* Numbers are a good stress test — transcription systems make characteristic errors on digit strings, and you will want to know what they are before you design around them.

For my five-second recording, tiny.en had a real-time factor of 0.21x and transcribed “testing testing 1, 2, 3.” base.en had a real-time factor of 0.37x and transcribed “Testing, testing, one, two, three.” Both got the words and numbers right. For a system that needs to answer quickly, I would use tiny.en here because base.en took longer without a meaningful accuracy improvement on this recording.

## C. Turn-taking: knowing when someone has stopped talking

Everything so far has worked on fixed audio files. A real conversational device does not get told when to start and stop recording — it has to decide. This is the problem that makes speech interfaces hard, and it is mostly not a speech recognition problem.

We use a **voice activity detector** (VAD) to segment the microphone stream into utterances. `listen.py` runs Silero VAD continuously and hands each detected utterance to faster-whisper:

```
(.venv) $ cd speech-scripts
(.venv) $ python listen.py
```

Speak, pause, and watch it transcribe. Now change the endpointing threshold — the amount of silence the system requires before it decides your turn is over:

```
(.venv) $ python listen.py --min-silence 0.2
(.venv) $ python listen.py --min-silence 1.5
```

\*\***Try both extremes, and something in between. Describe what each one feels like to talk to. Note specifically: at 0.2s, what kinds of normal speech get cut off? At 1.5s, what does the delay make the system seem like?**\*\*

There is no correct value. A system that takes drink orders and a system that listens to someone think out loud want very different thresholds, and the right one depends on what your users are doing with their pauses.

At 0.2 seconds, the system split my sentence after “I want to have,” before I finished saying what I wanted. At 0.7 seconds, it treated “Yeah” as a complete turn and put the following words in another turn. Even at 1.5 seconds, my longer pause split the sentence. The longer threshold also made me wait before seeing a response, so the device felt slower. I would choose a threshold based on how much users normally pause while answering.

### The complete loop

`echo_bot.py` puts the pieces together: it listens, endpoints, transcribes, and speaks a reply through Piper. The dialogue policy is deliberately trivial — it repeats what you said — so that everything you notice is a property of the timing rather than the content.

```
(.venv) $ python echo_bot.py
```

## D. Storyboard

Storyboard and/or use a Verplank diagram to design a speech-enabled device. (Stuck? Make a device that talks for dogs. If that is too stupid, find an application that is better than that.)

\*\***Post your storyboard and diagram here.**\*\*

Write out what you imagine the dialogue to be. Use cards, post-its, or whatever method helps you develop alternatives or group responses.

<img width="300" height="300" alt="WechatIMG338" src="https://github.com/user-attachments/assets/f66b0989-ee4e-496e-863c-80a3e9d2e684" />


\*\***Please describe and document your process.**\*\*

Your script should include the pauses. Where does your device wait, and for how long? You now know from Part C that this is a parameter you have to choose, not something that happens for free.

### Design process

I designed a voice-controlled robot vacuum for someone who wants to clean a specific room without opening an app. I started with the command “Clean the living room,” then added a choice of cleaning mode and a confirmation before the vacuum starts. I also included an error response for when the vacuum does not understand the room. In Part C, the 0.2-second silence threshold cut my sentence short, so I chose 1.0 second of silence for this design. This timing is a starting point that I would check with a user.

### Imagined dialogue

- User: “Clean the living room.”
- Device: “Standard or quiet mode?”
- *Wait until the user has been silent for 1.0 second.*
- User: “Quiet.”
- Device: “Start cleaning the living room in quiet mode?”
- *Wait until the user has been silent for 1.0 second.*
- User: “Yes.”
- Device: “Starting now.”

If the device does not understand the room, it asks, “Which room would you like me to clean?” and waits for another answer.


## E. Acting out the dialogue

Find a partner, and *without sharing the script with your partner* try out the dialogue you've designed, where you (as the device designer) act as the device you are designing. Please record this interaction (for example, using Zoom's record feature).

\*\***Describe if the dialogue seemed different than what you imagined when it was acted out, and how.**\*\*


https://github.com/user-attachments/assets/ea18b440-86b3-4564-a440-364945e7c5c6

When we acted out the dialogue, the user said “clean the table” instead of using the exact wording I had imagined in the script. The overall interaction still worked, but this showed that users may express the same request in different ways. The one-second pause gave the user enough time to finish speaking, and the confirmation step helped make sure the device understood the cleaning target correctly before starting. This made me realize that the real system should support flexible wording instead of expecting one exact command.


---

# Lab 3 Part 2

For Part 2, you will redesign the interaction with the speech-enabled device using the data collected, as well as feedback from part 1.

## Prep for Part 2

1. What are concrete things that could use improvement in the design of your device? For example: wording, timing, anticipation of misunderstandings.
2. What are other modes of interaction *beyond speech* that you might also use to clarify how to interact? In particular: how does someone know when the device is listening, and when it is thinking? You have a screen and an LED.
3. Make a new storyboard, diagram and/or script based on these reflections.
4. (optional) Integrate [input devices](inputs.md) in the system

### What we want to improve

In our Part 1 acting exercise, the participant said “clean the table” instead of naming a room. Our original dialogue did not explain how the vacuum would handle that request. In the revised version, the device asks whether the user means the area around the table in the living room. It then asks for a cleaning mode and confirms the full request before starting.

We chose 1.0 second of silence to end a turn as a starting point based on our Part 1 timing experiments. We will check whether this gives participants enough time to finish speaking.

### Other ways to show what the device is doing

The Pi uses a microphone to hear the participant and a speaker to reply. The terminal shows `Listening...`, `Thinking...`, and `Speaking...` so we can observe when the device is ready, processing speech, or replying. The controller is operated by a group member out of the participant’s view. Cleaning is simulated; the Pi does not move or vacuum.

### Revised dialogue / storyboard script

1. Device: “I am ready. Tell me what to clean.”
2. User: “Clean the table.” After 1.0 second of silence, the device starts processing.
3. Device: “Do you mean the area around the table in the living room?”
4. User: “Yes.” Device: “Would you like standard or quiet mode?”
5. User: “Quiet.” Device: “Should I start cleaning the living room in quiet mode?”
6. User: “Yes.” Device: “Starting now. I am cleaning the living room.” The controller changes the simulated status to `CLEANING`.
7. User: “How is it going?” Device: “I am still cleaning the living room.”
8. User: “Stop.” Device: “Cleaning stopped.” The controller changes the status to `STOPPED`.

If the user says “no” when asked about the table, the device asks which room to clean. If it does not understand a response, it asks the user to repeat it. This script shows the interaction we intend to test; participants may say something different.

### How the prototype and controller work

The participant speaks into the Pi’s USB microphone. After each spoken turn, the hidden operator sees the transcription and chooses the device’s next response in the controller terminal. The Pi speaks that response through the USB speaker. The operator can type a custom response if the participant says something unexpected.

To run the prototype from the Lab 3 virtual environment:

```bash
cd ~/Interactive-Lab-Hub/'Lab 3'/speech-scripts
python vacuum_wizard.py --min-silence 1.0
```

The controller offers these choices: `room`, `clarify`, `mode`, `confirm`, `start`, `progress`, `pause`, `resume`, `stop`, `repeat`, and `custom`. The `CLEANING` status is only simulated.ion should be neat, focused on your own work, and easy to read for grading.
</details>

### Revised storyboard
<img width="300" height="300" alt="4581791148428_ pic" src="https://github.com/user-attachments/assets/38030718-78e4-4f9b-a8b4-92a6bbf66b09" />


## Prototype your system

The system should:
* use the Raspberry Pi
* use one or more sensors
* require participants to speak to it

[Watch our voice-controlled vacuum prototype](https://youtu.be/1c3hi0LVD9k)

## Test the system

Try to get at least two people to interact with your system. (Ideally, you would inform them that there is a wizard *after* the interaction, but we recognize that can be hard.)

Answer the following:

### What worked well about the system and what didn't?
The system worked well at guiding users through a simple cleaning task using voice interaction. Participants were able to give commands naturally, and the one-second silence threshold generally gave them enough time to finish speaking before the system responded. The confirmation step was also useful because it reduced the chance of starting the wrong cleaning task. However, speech recognition was not always perfect, especially when users spoke quickly or used unexpected wording. The system also depended on the Wizard to choose the correct response, so it was not fully autonomous.


### What worked well about the controller and what didn't?
The controller was simple and easy to use because the Wizard could select from predefined responses such as clarification, mode selection, confirmation, and start. This made it possible to react quickly during the interaction while keeping the device responses consistent. However, the controller required the Wizard to read the transcription and manually choose a response every turn. This could create delays, and it would become difficult to manage if the conversation became longer or more complex.


### What lessons can you take away from the WoZ interactions for designing a more autonomous version of the system?
The WoZ interactions showed that users do not always use the exact phrases we expect. A more autonomous system should recognize different ways of expressing the same cleaning request and should be able to recover from misunderstandings by asking clarification questions. It should also automatically manage dialogue state, such as remembering the cleaning location and selected mode, instead of relying on the Wizard to track them manually. Timing is also important, because the system needs to respond quickly without interrupting the user.


### How could you use your system to create a dataset of interaction? What other sensing modalities would make sense to capture?
The system could save each user utterance, the speech-to-text result, the Wizard’s selected response, and the timing between turns. This would create a dataset showing how people naturally phrase cleaning commands and how the system should respond. It would also be useful to record whether the transcription was correct and whether clarification was needed. Other sensing modalities could include proximity sensing to detect when a user approaches the device, a camera to observe gestures or user attention, and touch or button input for confirmation or stopping the cleaning task.

<details>
  <summary><strong>Submission Cleanup Reminder (Click to Expand)</strong></summary>

  **Before submitting your README.md:**
  - This readme.md file has a lot of extra text for guidance.
  - Remove all instructional text and example prompts from this file.
  - You may either delete these sections or use the toggle/hide feature in VS Code to collapse them for a cleaner look.
  - Your final submission should be neat, focused on your own work, and easy to read for grading.
</details>

