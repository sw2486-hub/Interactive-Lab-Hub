# Interactive Prototyping: The Clock of Pi

> **Restoration note:** This lab's writeup and supporting materials were recovered from [Bowei Huang’s Lab 2 archive](https://github.com/bh654-dev/Interactive-Lab-Hub/tree/315fe334acfa5180628ad4de28942d976c8ad396/Lab%202). The original collaboration credits and writeup are preserved below.

**Bowei Huang(bh654),
Shengye Wang**

Does it feel like time is moving strangely during this semester?

For our first Pi project, we will pay homage to the [timekeeping devices of old](https://en.wikipedia.org/wiki/History_of_timekeeping_devices) by making simple clocks.

It is worth spending a little time thinking about how you mark time, and what would be useful in a clock of your own design.

**Please indicate anyone you collaborated with on this Lab here.**
Be generous in acknowledging their contributions! And also recognizing any other influences (e.g. from YouTube, Github, Twitter) that informed your design. 

## Prep

1. ### Set up your Lab 2 Github

At the start of lab Wednesday, ensure you have the latest lab content by updating your forked repository. 

**📖 [Follow the step-by-step guide for safely updating your fork](pull_updates/README.md)**

This guide covers how to pull updates without overwriting your completed work, handle merge conflicts, and recover if something goes wrong.


2. ### Get Kit and Inventory Parts
Take inventory of the kit parts that you have, and note anything that is missing:

***Update your [parts list inventory](partslist.md)***

3. ### Prepare your Pi for lab this week
[Follow these instructions](prep.md) to download and burn the image for your Raspberry Pi before lab Wednesday.




## Overview
For this assignment, you are going to 

A) [Connect to your Pi](#part-a)  

B) [Try out cli_clock.py](#part-b) 

C) [Set up your RGB display](#part-c)

D) [Try out clock_display_demo](#part-d) 

E) [Modify the code to make the display your own](#part-e)

F) [Make a short video of your modified barebones PiClock](#part-f)

G) [Sketch and brainstorm further interactions and features you would like for your clock for Part 2.](#part-g)

## The Report
This readme.md page in your own repository should be edited to include the work you have done. You can delete everything but the headers and the sections between the \*\*\***stars**\*\*\*. Write the answers to the questions under the starred sentences. Include any material that explains what you did in this lab hub folder, and link it in the readme.

Labs are due on Sunday midnight. Make sure this page is linked to on your main class hub page.

## Part A. 
### Connect to your Pi
Just like you did in the lab prep, ssh on to your pi. Once you get there, create a Python environment (named venv) by typing the following commands.

```
ssh pi@<your Pi's IP address>
...
pi@raspberrypi:~ $ python -m venv venv
pi@raspberrypi:~ $ source venv/bin/activate
(venv) pi@raspberrypi:~ $ 

```
### Setup Personal Access Tokens on GitHub
Set your git name and email so that commits appear under your name.
```
git config --global user.name "Your Name"
git config --global user.email "yourNetID@cornell.edu"
```

The support for password authentication of GitHub was removed on August 13, 2021. That is, in order to link and sync your own lab-hub repo with your Pi, you will have to set up a "Personal Access Tokens" to act as the password for your GitHub account on your Pi when using git command, such as `git clone` and `git push`.

Following the steps listed [here](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens) from GitHub to set up a token. Depends on your preference, you can set up and select the scopes, or permissions, you would like to grant the token. This token will act as your GitHub password later when you use the terminal on your Pi to sync files with your lab-hub repo.

### Part A Completion

I successfully connected to my Raspberry Pi through SSH, created and activated a Python virtual environment, and configured my Git name and Cornell email. I also created a GitHub Personal Access Token for cloning and pushing my Lab Hub repository from the Pi.

## Part B. 
### Try out the Command Line Clock
Clone your own lab-hub repo for this assignment to your Pi and change the directory to Lab 2 folder (remember to replace the following command line with your own GitHub ID):

```
(venv) pi@raspberrypi:~$ git clone https://github.com/<YOURGITID>/Interactive-Lab-Hub.git
(venv) pi@raspberrypi:~$ cd Interactive-Lab-Hub/Lab\ 2/
```
Depends on the setting, you might be asked to provide your GitHub user name and password. Remember to use the "Personal Access Tokens" you just set up as the password instead of your account one!

Check if the directory has clone sucessfully, you should see the Interactive-Lab-Hub under the home directory listed:
```
(venv) pi@raspberrypi:~ $ ls
Bookshelf      Documents            Music     Public                 venv
create_img.sh  Downloads            pi-apps   screen_boot_script.py  Videos
Desktop        Interactive-Lab-Hub  Pictures  Templates
(venv) pi@raspberrypi:~ $
```


Install the packages from the requirements.txt and run the example script `cli_clock.py`:

```
(venv) pi@raspberrypi:~/Interactive-Lab-Hub/Lab 2 $ pip install -r requirements.txt
(venv) pi@raspberrypi:~/Interactive-Lab-Hub/Lab 2 $ python cli_clock.py 
02/24/2021 11:20:49
```

The terminal should show the time, you can press `ctrl-c` to exit the script.
If you are unfamiliar with the Python code in `cli_clock.py`, have a look at [this Python refresher](https://hackernoon.com/intermediate-python-refresher-tutorial-project-ideas-and-tips-i28s320p). If you are still concerned, please reach out to the teaching staff!


## Part C. 
### Set up your RGB Display
We have asked you to equip the [Adafruit MiniPiTFT](https://www.adafruit.com/product/4393) on your Pi in the Lab 2 prep already. Here, we will introduce you to the MiniPiTFT and Python scripts on the Pi with more details.

<img src="https://cdn-learn.adafruit.com/assets/assets/000/082/842/large1024/adafruit_products_4393_iso_ORIG_2019_10.jpg" height="200" />

The Raspberry Pi 5 has a variety of interfacing options. When you plug the pi in the red power LED turns on. Any time the SD card is accessed the green LED flashes. It has standard USB ports and HDMI ports. Less familiar it has a set of 20x2 pin headers that allow you to connect a various peripherals.

<img src="https://maker.pro/storage/g9KLAxU/g9KLAxUiJb9e4Zp1xcxrMhbCDyc3QWPdSunYAoew.png" height="400" />

To learn more about any individual pin and what it is for go to [pinout.xyz](https://pinout.xyz/pinout/3v3_power) and click on the pin. Some terms may be unfamiliar but we will go over the relevant ones as they come up.

### Hardware (you have already done this in the prep)

From your kit take out the display and the [Raspberry Pi 5](https://www.google.com/url?sa=i&url=https%3A%2F%2Fwww.raspberrypi.com%2Fproducts%2Fraspberry-pi-5%2F&psig=AOvVaw330s4wIQWfHou2Vk3-0jUN&ust=1757611779758000&source=images&cd=vfe&opi=89978449&ved=0CBMQjRxqFwoTCPi1-5_czo8DFQAAAAAdAAAAABAE)

Line up the screen and press it on the headers. The hole in the screen should match up with the hole on the raspberry pi.

<p float="left">
<img src="https://cdn-learn.adafruit.com/assets/assets/000/087/539/medium640/adafruit_products_4393_quarter_ORIG_2019_10.jpg?1579991932" height="200" />
<img src="https://cdn-learn.adafruit.com/assets/assets/000/082/861/original/adafruit_products_image.png" height="200">
</p>

### Testing your Screen

The display uses a communication protocol called [SPI](https://www.circuitbasics.com/basics-of-the-spi-communication-protocol/) to speak with the raspberry pi. We won't go in depth in this course over how SPI works. The port on the bottom of the display connects to the SDA and SCL pins used for the I2C communication protocol which we will cover later. GPIO (General Purpose Input/Output) pins 23 and 24 are connected to the two buttons on the left. GPIO 22 controls the display backlight.

To show you the IP and Mac address of the Pi to allow connecting remotely we created a service that launches a python script that runs on boot. For the following steps stop the service by typing ``` sudo systemctl stop piscreen.service --now```. Othwerise two scripts will try to use the screen at once. You may start it again by typing ``` sudo systemctl start piscreen.service --now```

We can test it by typing 
```
(venv) pi@raspberrypi:~/Interactive-Lab-Hub/Lab 2 $ python screen_test.py
```

You can type the name of a color then press either of the buttons on the MiniPiTFT to see what happens on the display! You can press `ctrl-c` to exit the script. Take a look at the code with
```
(venv) pi@raspberrypi:~/Interactive-Lab-Hub/Lab 2 $ cat screen_test.py
```

#### Displaying Info with Texts
You can look in `screen_boot_script.py` for how to display text on the screen!

#### Displaying an image

You can look in `image.py` for an example of how to display an image on the screen. Can you make it switch to another image when you push one of the buttons?

\*\*\***Include a picture of your own Raspberry Pi displaying the piscreen.service with your unique MAC address. Additionally, please provide another picture showing the successful completion of the screen test.**\*\*\*

<img width="300" alt="MAC address" src="https://github.com/user-attachments/assets/629c7239-b66c-494d-ac65-8771a313da34" />
<img width="300" alt="test_red" src="https://github.com/user-attachments/assets/5a01879b-5052-42ad-97fc-6358d7de5fc1" />




## Part D. 
### Set up the Display Clock Demo
Work on `screen_clock.py`, try to show the time by filling in the while loop (at the bottom of the script where we noted "TODO" for you). You can use the code in `cli_clock.py` and `stats.py` to figure this out.

### How to Edit Scripts on Pi
Option 1. One of the ways for you to edit scripts on Pi through terminal is using [`nano`](https://linuxize.com/post/how-to-use-nano-text-editor/) command. You can go into the `screen_clock.py` by typing the follow command line:
```
(venv) pi@raspberrypi:~/Interactive-Lab-Hub/Lab 2 $ nano screen_clock.py
```
You can make changes to the script this way, remember to save the changes by pressing `ctrl-o` and press enter again. You can press `ctrl-x` to exit the nano mode. There are more options listed down in the terminal you can use in nano.

Option 2. Another way for you to edit scripts is to use VNC on your laptop to remotely connect your Pi. Try to open the files directly like what you will do with your laptop and edit them. Since the default OS we have for you does not come up a python programmer, you will have to install one yourself otherwise you will have to edit the codes with text editor. [Thonny IDE](https://thonny.org/) is a good option for you to install, try run the following command lines in your Pi's ternimal:

  ```
  pi@raspberrypi:~ $ sudo apt install thonny
  pi@raspberrypi:~ $ sudo apt update && sudo apt upgrade -y
  ```

Now you should be able to edit python scripts with Thonny on your Pi.

Option 3. A nowadays often preferred method is to use Microsoft [VS code to remote connect to the Pi](https://www.raspberrypi.com/news/coding-on-raspberry-pi-remotely-with-visual-studio-code/). This gives you access to a fullly equipped and responsive code editor with terminal and file browser.  

Pro Tip: Using tools like [code-server](https://coder.com/docs/code-server/latest) you can even setup a VS Code coding environment hosted on your raspberry pi and code through a web browser on your tablet or smartphone! 

### My Display Clock

I updated `screen_clock.py` to display the current date and time on the MiniPiTFT. The clock updates every second.

<img width="300" alt="clock_red" src="https://github.com/user-attachments/assets/664399a8-f234-42f8-b606-602b49085fea" />


## Part E. Read Part 2. Sketch and brainstorm further interactions and features you would like for your clock.

One potential source of ideas might be thinking about other clocks and timekeeping devices for inspiration.

Another might be novel units of time. How do you measure a year? [In daylights? In midnights? In cups of coffee?](https://www.youtube.com/watch?v=wsj15wPpjLY)

We strongly discourage literal digital or analog clock display: Be creative.


### Cat Clock

For my clock concept, I wanted to represent time through a cat's daily routine instead of using a traditional digital or analog clock. The Cat Clock shows what the cat currently needs throughout the day, such as eating, playing, resting, or sleeping.

The cat has two meal times and three play sessions during the day. Between these activities, the cat can be resting, waiting, or sleeping. Instead of constantly checking the exact time, the user can understand the part of the day by looking at the cat's current activity.

The two buttons on the MiniPiTFT can also be used for interaction. One button can switch between different screens, while the other can respond to the cat's current need, such as feeding the cat or playing with it.


<img width="300" alt="WechatIMG327" src="https://github.com/user-attachments/assets/a2525895-87ad-4ce5-8c25-7cd6158500cb" />
<img width="300" alt="WechatIMG325" src="https://github.com/user-attachments/assets/9a09c01d-4d44-41cc-b9c6-d1a298fdd410" />



**Put the names of the people you gave feedback to here. (Even better, add links to their repos here!)**
Tony Wang https://github.com/TonyW755/Interactive-Lab-Hub/blob/Fall2026/Lab%202/README.md<br>
Yangchen Jin https://github.com/MortalJin/Interactive-Lab-Hub/tree/Fall2026/Lab%202<br>
Jindi Chai & Yilin Wu https://github.com/yw2895-ship-it/Interactive-Lab-Hub/blob/Fall2026/Lab%202/README.md<br>

# Lab 2 Part 2

## Prep 

1. Pick up remaining parts for kit on Wednesday lab class. Check the updated [parts list inventory](partslist.md) and let the TA know if there is any part missing.

2. Look at and give feedback on the Part E. for at least 3 other people in the class and get 3 people to comment on your Part E!)
**Put the feedback for your ideas here.**

Three groups gave us feedback on our Virtual Cat Clock idea. They thought using a cat’s daily routine to represent time was creative and easy to understand. They also liked the different cat states and the button interactions because they make the clock feel more engaging. One area for improvement is to make the transitions between different states clearer and provide more obvious visual feedback when the user interacts with the cat.

1. I also have a cat, so I found your project very practical and relatable. Kittens need regular feeding times and enough playtime every day, but I sometimes forget to put out food or get too busy to play with my cat for long enough. This clock could be a really helpful reminder for both feeding and playtime, and it could make it easier for cat owners to maintain a consistent routine for their pets. One suggestion would be to make the reminders customizable. For example, users could set different feeding and playtime schedules, since each cat has different routines and needs. It could also be helpful if the clock used different light colors or patterns for feeding versus playtime, so the reminder is easy to understand at a glance. (Yilin Wu)
2. I really like the idea of showing time through what the cat is doing instead of just showing numbers. One thing I was a little confused about at first was what each button does. Maybe you could add a small label or icon on the screen so the user knows which button changes the screen and which one interacts with the cat. I think that would make it easier to use without needing an explanation.
3. I think the different cat activities are cute, especially the feeding and playing parts. It might be nice if the cat reacted a little differently depending on what the user does, instead of always showing the same response. You could also show what the cat is going to do next or when the next activity will happen. That would make it feel more like taking care of a virtual pet and also make the clock more useful.

## Update your Lab Hub

[Update your Lab Hub](pull_updates/README.md) to get the latest content and requirements for Part 2.

## Modify the barebones clock to make it your own

Start small, pick just one element of your overall idea, just to show you have a handle on the code and components.

For our barebones prototype, we focused on one simple interaction from our Virtual Cat Clock idea: feeding the cat.

The screen first shows a cat with the message **"Time to eat!"**. The user can press the physical B button on the MiniPiTFT to feed the cat. After the button is pressed, the screen displays **"Yummy! Thank you!"** and then changes to **"Let's play!"**.

This prototype helped us test the basic interaction between the MiniPiTFT display, the physical button, and different cat states before building the complete daily routine in our final version.

### Barebones Prototype Code

The code for our barebones prototype is in `cat_clock_1.py`.

\*\*\***Put a copy of your code in your Lab 2 Github repo.**\*\*\*

## Make a short video of your modified barebones PiClock

\*\*\***Take a video of your barely modified PiClock.**\*\*\*



https://github.com/user-attachments/assets/75cab025-636c-45fb-9124-7f4c03797d87



After you edit and work on the scripts for Lab 2, the files should be upload back to your own GitHub repo! You can push to your personal github repo by adding the files here, commiting and pushing.

```
(venv) pi@raspberrypi:~/Interactive-Lab-Hub/Lab 2 $ git add .
(venv) pi@raspberrypi:~/Interactive-Lab-Hub/Lab 2 $ git commit -m 'your commit message here'
(venv) pi@raspberrypi:~/Interactive-Lab-Hub/Lab 2 $ git push
```

After that, Git will ask you to login to your GitHub account to push the updates online, you will be asked to provide your GitHub user name and password. Remember to use the "Personal Access Tokens" you set up in Part A as the password instead of your account one! Go on your GitHub repo with your laptop, you should be able to see the updated files from your Pi!

## Now, make your own PiClock

Do take advantage of having done the previous iteration to refine and simplify your design.

** Insert any updates ideas, sketches, [Verplank diagrams](https://ccrma.stanford.edu/courses/250a-fall-2004/IDSketchbok.pdf))!, storyboards for your ideas **
### Final Design: Virtual Cat Clock

After testing our barebones prototype, we expanded the idea into a complete **Virtual Cat Clock**. Instead of using a traditional clock that only displays numbers, our design represents the passage of time through a virtual cat's daily routine.

The main idea is that the cat changes its activity as time passes. Throughout the day, the cat sleeps, eats, plays, and waits for the user. This makes checking the clock feel more like taking care of a virtual pet rather than simply reading the time.

We kept the interaction simple by using the two physical buttons on the MiniPiTFT:

- **Button A – Switch Screen:** Switches between the main Cat Clock screen and the Cat Daily Routine screen.
- **Button B – Interact:** Allows the user to respond to the cat, such as feeding the cat or playing with it.

The current time is also displayed at the top of the Cat Clock screen so that the prototype still works as a clock while the cat provides a more playful representation of time.

### Final Interaction Flow

Our final prototype follows a simplified version of the cat's daily routine:

**Sleep → Meal → Play → Waiting → Meal → Play → Waiting → Meal → Sleep**

#### 1. Sleep

The cat begins in the **Sleep** state. Its eyes are closed and "Zzz" appears next to the cat.

The screen displays:

**"Sleeping..."**

In our demo version, the sleep state automatically moves to the next state after a few seconds. This allows us to demonstrate an entire day without waiting for the actual real-world schedule.

#### 2. Meal

After sleeping, the cat enters the **Meal** state.

The screen displays:

**"Time to eat!"**

The user can press **Button B** to feed the cat.

After the user presses the button, the cat responds with:

**"Yummy! Thank you!"**

This provides immediate feedback so the user knows that the interaction was successfully received. The clock then moves to the Play state.

#### 3. Play

After eating, the cat wants to play.

The screen displays:

**"Let's play!"**

The user can press **Button B** again to interact with the cat.

After the button is pressed, the cat responds with:

**"That was fun!"**

The clock then moves to the Waiting state.

#### 4. Waiting

During the **Waiting** state, the cat is waiting while the user is busy with other activities.

The screen displays:

**"Waiting..."**

This represents longer periods of the day when the user may be at school, working, or away from the cat. For the demonstration, this state automatically moves forward after a few seconds.

#### 5. Repeating the Daily Routine

The Meal, Play, and Waiting states appear multiple times to represent different parts of the cat's day.

The complete demo sequence is:

**Sleep → Meal → Play → Waiting → Meal → Play → Waiting → Meal → Sleep**

For example, the different meal states can represent the cat eating in the morning, evening, and before bedtime.

After the final meal, the cat returns to the Sleep state, completing one full daily cycle.

### Daily Routine Screen

We also added a second screen to make the relationship between the cat's activities and time easier to understand.

At any point, the user can press **Button A** to switch from the Cat Clock to the **Cat Daily Routine** screen.

The routine screen shows examples of the cat's schedule:

- **8:00 AM – Meal**
- **Morning – Play**
- **Daytime – Sleep / Wait**
- **5:30 PM – Meal**
- **11:30 PM – Meal + Sleep**

Pressing **Button A** again returns the user to the main Cat Clock screen.

This second screen connects the abstract cat states with a more recognizable daily schedule while still keeping the main clock interface simple.

### From Barebones Prototype to Final PiClock

Our barebones prototype only tested one small part of the idea:

**Time to eat → Press Button B → Yummy! Thank you! → Let's play!**

This helped us confirm that we could successfully connect the physical button input with changes on the MiniPiTFT display.

For the final version, we expanded this interaction by adding:

- Multiple cat states
- A complete daily routine
- Feeding interaction
- Playing interaction
- Automatic state transitions
- Different visual expressions for the cat
- A second Daily Routine screen
- Button A for screen switching
- Button B for interacting with the cat
- A real-time clock display

This iteration allowed us to move from one simple interaction to a more complete interactive clock experience.

### Demo Mode

For the final prototype, we use an accelerated **demo mode**. Sleep and Waiting states last only a few seconds instead of several hours.

This does not represent the actual length of those activities. It is used so that the complete interaction flow can be demonstrated in a short video without waiting for an entire day.

The Daily Routine screen shows how these states would correspond to different times in a real implementation.



\*\*\***Put a copy of your code in your Lab 2 Github repo.**\*\*\*

### Final Code

The final version of our Virtual Cat Clock is implemented in:

`cat_clock_2.py`

The earlier barebones version is kept separately in:

`cat_clock_1.py`

Keeping both versions allows us to show how the project developed from a simple interaction into the complete PiClock.

\*\*\***Take a video of your PiClock.**\*\*\*



https://github.com/user-attachments/assets/7e4f93be-ae23-4eb2-9493-425e4277d66d



As always, make sure you document contributions and ideas from others (and AI) explicitly in your writeup.

You are permitted (but not required) to work in groups and share a turn in; you are expected to make equal contribution on any group work you do, and N people's group project should look like N times the work of a single person's lab.  Make sure the page for the group turn in is linked to your personal Interactive Lab Hub page. 

### Contributions and Use of AI

We developed the Virtual Cat Clock concept, daily routine, interaction flow, storyboard, and physical interaction design as a group. We tested the prototype on the Raspberry Pi and iterated on the design based on our testing and feedback.

AI was used to help us translate the interaction design into Python code, organize the different cat states, troubleshoot parts of the implementation, and improve the documentation. We made the design decisions, tested the code on the Raspberry Pi, and refined the prototype based on the actual behavior of the device.


