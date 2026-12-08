#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
City of Cinders - "Submission & Talk Expansion" patcher.

Adds new content to the existing SugarCube build *without touching*:
  * the story format / engine inside the HTML,
  * any existing media path (every img/... reference below is copied from the
    original file, nothing new is invented),
  * the original story idea (it only deepens the existing corruption /
    gang-domination loop).

What it does:
  1. Injects a batch of new passages (talks, submissive MC scenes, events,
     widgets, extra StoryInit state).
  2. Appends hook-links/widget-calls into existing passages (idempotent:
     re-running the script will not duplicate hooks).

Usage:  python3 tools/patch_submission.py "City of Cinders.html"
"""
import html
import os
import re
import sys

MARK = "<!-- SUBX -->"  # marker used inside passages to keep hooks idempotent

# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def enc(t: str) -> str:
    return (t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
             .replace('"', "&quot;").replace("'", "&#39;"))


# --------------------------------------------------------------------------
# media tag normaliser: the build mixes .webp/.gif stills with .webm clips,
# so make sure an <img> never points at a clip and a <video> never at a still.
# --------------------------------------------------------------------------
IMG_EXT = r"(?:png|jpg|jpeg|webp|gif)"
VID_EXT = r"(?:webm|mp4|m4v)"


def normalize_media(text: str) -> str:
    # <video ... src="something.webp/gif" ...></video>   -> still image
    text = re.sub(
        r'<video\b[^>]*?src="([^"]+\.' + IMG_EXT + r')"[^>]*>\s*</video>',
        r'<img src="\1" alt="" style="max-width:60%;">', text)
    # <video><source src="something.gif"></video>        -> still image
    text = re.sub(
        r'<video\b[^>]*>\s*<source\s+src="([^"]+\.' + IMG_EXT + r')"[^>]*>\s*</video>',
        r'<img src="\1" alt="" style="max-width:60%;">', text)
    # <img src="something.webm">                         -> looping clip
    text = re.sub(
        r'<img\s+src="([^"]+\.' + VID_EXT + r')"[^>]*>',
        r'<video src="\1" autoplay muted loop style="max-width:60%;"></video>', text)
    return text


def dec(t: str) -> str:
    return html.unescape(t)


# --------------------------------------------------------------------------
# 1. NEW PASSAGES
# --------------------------------------------------------------------------
PASSAGES = {}


def P(name, text):
    PASSAGES[name] = text.strip("\n") + "\n"


# ==========================================================================
# 1a. DEEPER "TALK" DIALOGUE (more lines behind the talk button)
# ==========================================================================

P("lilsistalk2", r"""
<<if $energy < 10>>
You are too tired to keep talking (need at least 10 energy).
[[Back->lilsistalkmenu]]
<<else>>
<<silently>>
<<set $energy -= 10>>
<<set $lilsisLove += 4>>
<<advanceHour>>
<</silently>>
<<if $lilsisCorruption >= 60 and random(1,100) > 40>>
<<set _t to random(1,2)>>
<<if _t is 1>>
<<lilsis>>Can I ask you something weird?<</lilsis>>
She's sitting sideways on the couch now, legs pulled up, chin on her knee.
<<player>>Weird is my specialty.<</player>>
<<lilsis>>When you look at me lately... do you look at me like a sister? Or like a girl?<</lilsis>>
The room gets very quiet. She doesn't look away.
<<player>>...Like both. And I hate that I can't separate them anymore.<</player>>
<<lilsis>>Good.<</lilsis>>
She says it fast, almost embarrassed, then laughs at herself.
<<lilsis>>I mean — not good. But at least I'm not the only one going crazy in this house.<</lilsis>>
She leans her head on your shoulder and stays there. Neither of you says anything for a while.
<<else>>
<<lilsis>>You keep staring at my chest when you think I'm not looking.<</lilsis>>
<<player>>I do not.<</player>>
<<lilsis>>You literally just did it. Right now.<</lilsis>>
She rolls her eyes, but she's half smiling, and she doesn't pull her shirt back up.
<<lilsis>>It's okay. I like that you're weak like that. It makes you easier to be around.<</lilsis>>
<<player>>That's a horrible compliment.<</player>>
<<lilsis>>It's the only kind I know how to give anymore.<</lilsis>>
She shifts closer, and her voice drops into something that isn't a sister's voice at all.
<<lilsis>>If you want to look, $player... then look properly.<</lilsis>>
<</if>>
<<elseif $lilsisCorruption >= 30 and random(1,100) > 60>>
<<set _t to random(1,2)>>
<<if _t is 1>>
<<player>>You've changed. Not just... physically. You talk differently.<</player>>
<<lilsis>>What, worse?<</lilsis>>
<<player>>Older. Sharper. Like you stopped waiting for someone to save us.<</player>>
She's quiet for a second, and then something in her face closes up and reopens differently.
<<lilsis>>I did stop. You want to know when? It was the night I stopped screaming when they came in and started counting the seconds instead.<</lilsis>>
<<player>>Lily...<</player>>
<<lilsis>>Don't do the sad voice. I'm not telling you so you can feel bad. I'm telling you because you're the only one I trust with the actual truth.<</lilsis>>
She takes your hand and squeezes it hard, harder than she means to.
<<lilsis>>Just don't leave me here alone with it.<</lilsis>>
<<else>>
<<lilsis>>Do you remember when mom used to make us breakfast on Sundays? Real breakfast. Eggs and everything.<</lilsis>>
<<player>>I remember you always eating the burnt one so I wouldn't have to.<</player>>
<<lilsis>>...I forgot that. But yes. That sounds like me.<</lilsis>>
She laughs, then stops laughing, then just sits with it.
<<lilsis>>Why am I losing things? I can remember every bad night in this house perfectly, but the good stuff is going soft, like a photo left in the sun.<</lilsis>>
<<player>>Then I'll remember it for both of us. That's what I'm for.<</player>>
<<lilsis>>That's a lot of weight for one person.<</lilsis>>
<<player>>I've carried worse with less.<</player>>
<</if>>
<<else>>
<<switch random(1,3)>>
<<case 1>>
<<player>>Tell me something nobody else knows about you.<</player>>
<<lilsis>>...Sometimes I go stand in the bathroom and pretend I'm somewhere else. I pick a place, and I describe it in my head. The tile is the sea. The light is the sun.<</lilsis>>
<<player>>Where do you go?<</player>>
<<lilsis>>A house with a garden. Not big. Just green.<</lilsis>>
<<player>>What's in the garden?<</player>>
<<lilsis>>Tomatoes, because you can grow them almost anywhere. And a chair that faces the sun, because I want to be the kind of person who sits in a chair and does nothing.<</lilsis>>
She says it lightly, but her eyes are wet, and she wipes them fast and pretends it's dust.
<<case 2>>
<<player>>Do you think we're going to get out of this?<</player>>
<<lilsis>>Honestly?<</lilsis>>
<<player>>Honestly.<</player>>
<<lilsis>>I think we survive it. I don't think we come out the same. Those are different things and nobody in the world talks about the second one.<</lilsis>>
<<player>>You've thought about this a lot.<</player>>
<<lilsis>>There's not much else to do at night, $player. Everyone else is asleep and I'm lying there counting.<</lilsis>>
<<player>>Then count out loud with me next time. It's less lonely with two.<</player>>
<<lilsis>>...Yeah. Okay. Yeah, I can do that.<</lilsis>>
<<case 3>>
<<player>>You never talk about what happened to you in here.<</player>>
<<lilsis>>Would it help?<</lilsis>>
<<player>>Maybe. Maybe not. It would stop you carrying it alone.<</player>>
She's silent long enough that you think she isn't going to answer.
<<lilsis>>I don't remember all of it. That's the part that scares me. Not the nights I remember — the ones I don't.<</lilsis>>
<<player>>Then we'll write down the ones you do remember. All of them. That way at least there's a list.<</player>>
<<lilsis>>That's... weirdly comforting. You're so weird, $player.<</lilsis>>
<<default>>
<<player>>Hey. Look at me.<</player>>
She looks up, and you can see how tired she is under the smile she's been wearing all day.
<<player>>You don't have to be okay in front of me.<</player>>
<<lilsis>>That's the thing nobody gets. If I stop being okay, then who?<</lilsis>>
<<player>>Then me. That's the deal. That's always been the deal.<</player>>
She nods once, fast, and looks at the ceiling so she doesn't cry.
<<lilsis>>Deal.<</lilsis>>
<</switch>>
<</if>>
<em>Love increased.</em>

[[Talk more->lilsistalk2]]
[[Back->lilsistalkmenu]]
<</if>>
""")

P("bigsistalk2", r"""
<<if $energy < 10>>
You are too tired to keep talking (need at least 10 energy).
[[Back->bigsistalkmenu]]
<<else>>
<<silently>>
<<set $energy -= 10>>
<<set $bigsisLove += 4>>
<<advanceHour>>
<</silently>>
<<if $bigsisCorruption >= 65 and random(1,100) > 40>>
<<set _t to random(1,2)>>
<<if _t is 1>>
<<bigsis>>Sit down. I want to say something and I want you to not be a baby about it.<</bigsis>>
<<player>>That's a great start.<</player>>
<<bigsis>>I've been thinking about you. In the bad way. The way that makes me embarrassed after.<</bigsis>>
She doesn't blush, because Kendra has decided blushing is for other people. She just watches you.
<<bigsis>>I hate that they did this to me. I love that I stopped fighting it. That's the whole truth and I'm only telling you because you already know.<</bigsis>>
<<player>>I know.<</player>>
<<bigsis>>Good. Then I don't have to explain it.<</bigsis>>
She leans back, spreads out, takes up twice the couch on purpose.
<<bigsis>>Now say something nice to me before I get mean.<</bigsis>>
<<else>>
She's stretched out on the couch with her feet in your lap, playing with the hem of her shirt and clearly aware of exactly what it's doing to you.
<<bigsis>>You're doing the thing again.<</bigsis>>
<<player>>What thing?<</player>>
<<bigsis>>The thing where you stare at my tits and then get guilty about it. Pick one, $player. Staring or guilty. You can't have both.<</bigsis>>
<<player>>...Staring.<</player>>
<<bigsis>>Hah! Correct answer.<</bigsis>>
She pulls the shirt up just enough to be unbearable, then drops it again and laughs at your face.
<<bigsis>>Later. Maybe. If you're less pathetic by then.<</bigsis>>
<</if>>
<<elseif $bigsisCorruption >= 30 and random(1,100) > 55>>
<<set _t to random(1,2)>>
<<if _t is 1>>
<<bigsis>>You want to know something stupid? I miss fighting with mom. Real fighting. About dumb shit like whose turn it was to clean.<</bigsis>>
<<player>>We can fight about dumb shit right now if you want.<</player>>
<<bigsis>>It's not the same. Everything matters too much now.<</bigsis>>
She's quiet, picking at a thread on the couch.
<<bigsis>>I used to think I was the strong one in this family. Then I found out strong is just what you call it when nobody's tested you yet.<</bigsis>>
<<player>>You're still the strongest person I know.<</player>>
<<bigsis>>Don't.<</bigsis>>
<<player>>I'm not lying.<</player>>
<<bigsis>>I know. That's why I said don't.<</bigsis>>
She turns her head away, and her voice comes out smaller than she'd allow to your face.
<<bigsis>>...Thanks, though.<</bigsis>>
<<else>>
<<bigsis>>So what's the plan? And don't say "we'll figure it out", I'll actually hit you.<</bigsis>>
<<player>>We keep the house standing, we keep them fed, and we don't let one of us disappear into that gang.<</player>>
<<bigsis>>That's not a plan, that's a wish with steps.<</bigsis>>
<<player>>It's a start.<</player>>
She thinks about it, chewing her thumbnail like she's running numbers.
<<bigsis>>Fine. You take the outside, I take the inside. If one of us goes quiet for too long, the other one comes looking. No exceptions, no "they're probably fine".<</bigsis>>
<<player>>Deal.<</player>>
<<bigsis>>Say it properly.<</bigsis>>
<<player>>No exceptions. I come looking.<</player>>
<<bigsis>>Good boy.<</bigsis>>
She says it like a joke. It doesn't land like a joke, and she knows it, and she lets the silence sit there.
<</if>>
<<else>>
<<switch random(1,3)>>
<<case 1>>
<<player>>You know you don't have to do everything alone, right?<</player>>
<<bigsis>>Ha. Where was that speech when I was doing everything alone?<</bigsis>>
<<player>>I was... getting stronger. Badly. Slowly.<</player>>
<<bigsis>>You were getting your ass kicked, you mean.<</bigsis>>
<<player>>That too.<</player>>
She snorts, and just like that the hard line of her shoulders drops.
<<bigsis>>You got better, though. I'll give you that. You used to flinch at everything. Now you flinch and then do it anyway.<</bigsis>>
<<player>>Is that a compliment from Kendra?<</player>>
<<bigsis>>It's an observation. Don't get excited. And never repeat it.<</bigsis>>
<<case 2>>
<<player>>Tell me something you actually like. Not sarcastic. Not a complaint.<</player>>
<<bigsis>>Ugh. Fine.<</bigsis>>
She thinks about it longer than you expected.
<<bigsis>>Your voice when you talk about the future. It's dumb. You're too hopeful for this neighborhood. But it's... not bad. It's the only sound in this house that doesn't sound beaten.<</bigsis>>
<<player>>That might be the nicest thing you've ever said to me.<</player>>
<<bigsis>>Then we're never speaking of it again.<</bigsis>>
<<case 3>>
<<player>>Do you ever think about what you'd be doing if none of this happened?<</player>>
<<bigsis>>All the time. Something stupid. Something with a uniform and bad tips.<</bigsis>>
<<player>>You'd be good at bad tips.<</player>>
<<bigsis>>I'd be excellent at bad tips.<</bigsis>>
She laughs properly, and it's the youngest she's sounded in weeks.
<<bigsis>>I wanted my own place. Stupid little apartment with a balcony and too many plants. I'd sit out there and judge the neighbors.<</bigsis>>
<<player>>We'll get you the balcony.<</player>>
<<bigsis>>Sure. And a pony.<</bigsis>>
<<player>>I'm serious.<</player>>
<<bigsis>>...I know. That's the problem with you.<</bigsis>>
<<default>>
<<player>>Rough day?<</player>>
<<bigsis>>Any day. All days. This one's just longer than usual.<</bigsis>>
<<player>>Want to be angry about it out loud? It helps.<</player>>
<<bigsis>>You know what actually helps? Not being talked to like a broken thing.<</bigsis>>
<<player>>You're not broken. You're just tired.<</player>>
<<bigsis>>...<</bigsis>>
<<bigsis>>Sit down then. If you're going to be like this, at least be comfortable about it.<</bigsis>>
She puts her feet in your lap, and you both stop pretending the day isn't heavy.
<</switch>>
<</if>>
<em>Love increased.</em>

[[Talk more->bigsistalk2]]
[[Back->bigsistalkmenu]]
<</if>>
""")

P("momtalk2", r"""
<<if $energy < 10>>
You are too tired to keep talking (need at least 10 energy).
[[Back->momtalkmenu]]
<<else>>
<<silently>>
<<set $energy -= 10>>
<<set $momLove += 4>>
<<advanceHour>>
<</silently>>
<<if $momGangcorr >= 60>>
<<set _t to random(1,2)>>
<<if _t is 1>>
You find her folding clothes that nobody asked her to fold, and she doesn't stop when you sit down.
<<mom>>You saw me like that. With them.<</mom>>
<<player>>...Yeah.<</player>>
<<mom>>I keep waiting for you to look at me like a son looks at his mother. You keep not doing it.<</mom>>
<<player>>Mom.<</player>>
<<mom>>Don't. If you start apologizing we'll both end up pretending it never happened, and I can't do that anymore. I'm too tired to pretend.<</mom>>
She folds the same shirt four times.
<<mom>>I'll tell you the truth, and then we'll never speak of it again. Part of me didn't hate it. And that part scares me more than they ever did.<</mom>>
<<player>>Then don't carry it alone.<</player>>
<<mom>>Look at you. You're the only man in this house who still says things like that.<</mom>>
<<else>>
<<mom>>Sit, sweetheart. I made tea with the last of the good leaves. Don't ask what's in it.<</mom>>
It tastes like nothing and everything, and you drink it because she made it for you.
<<mom>>I used to have a life, you know. Before. I had opinions about music. I had a favorite chair. I had a name people said without spitting first.<</mom>>
<<player>>They still do. I do.<</player>>
<<mom>>In this house. In here, maybe.<</mom>>
She wraps both hands around the cup and looks like she's somewhere else entirely.
<<mom>>I need one thing from you. When I stop being myself — and I can feel it happening some nights — I need you to still see me. Not the woman they made. Me.<</mom>>
<<player>>I see you. That's not going to change.<</player>>
<<mom>>...You say that so easily.<</mom>>
<<player>>It is easy.<</player>>
<<if $momCorruption >= 70>>
She holds your eyes a moment too long, then looks down at her tea, and her voice drops into something that doesn't belong in a kitchen at this hour.
<<mom>>You're too good to me. It's going to get me in trouble, one of these nights.<</mom>>
<</if>>
<</if>>
<<else>>
<<switch random(1,3)>>
<<case 1>>
<<player>>How are you holding up? Really?<</player>>
<<mom>>Really?<</mom>>
She puts down the rag she's been wiping the counter with and thinks about it, actually thinks, which she almost never lets herself do.
<<mom>>I feel like I'm holding a hundred plates and every day someone hands me another one. And I smile, because if I don't smile, you children will panic.<</mom>>
<<player>>You're allowed to drop a plate, mom.<</player>>
<<mom>>No, sweetheart. I'm not.<</mom>>
<<player>>Then let me hold some.<</player>>
She looks at you for a long moment, then hands you the rag like it's the heaviest thing in the world.
<<mom>>Okay. Just this one.<</mom>>
<<case 2>>
<<player>>Will you tell me about before? When you were young.<</player>>
<<mom>>Oh, you don't want those stories.<</mom>>
<<player>>I really do.<</player>>
She sits down across from you, and for a moment the lines around her eyes are laughing instead of tired.
<<mom>>I was a nightmare. Your grandmother used to say I'd argue with a wall if the wall started it. I skipped a whole week of school once to sit by the lake with a boy who wasn't worth it.<</mom>>
<<player>>And what did grandma do?<</player>>
<<mom>>She sat by the lake with me the next week. Just sat there. Didn't say a word until I did.<</mom>>
<<player>>Sounds like she knew what she was doing.<</player>>
<<mom>>She did. It's the only thing I ever learned from her that I actually used.<</mom>>
She reaches over and pushes your hair out of your face, and your throat gets tight in the way it does.
<<case 3>>
<<player>>Do you blame me? For any of this?<</player>>
<<mom>>No.<</mom>>
<<player>>You answered too fast.<</player>>
<<mom>>Because I've already had this conversation with myself a hundred times. I've blamed you, and then I've sat with it, and then I've put it down. It never once made the house safer.<</mom>>
<<player>>That's a very generous way to say it.<</player>>
<<mom>>It's the honest way. You are a child trying to be a man in a world that stopped keeping children safe. That's not a crime, it's just sad.<</mom>>
She takes your face in both hands, the way she used to when you were small.
<<mom>>You didn't do this to us. But you might be the reason we survive it. Those aren't the same thing.<</mom>>
<<default>>
<<player>>You should rest. I can handle the house tonight.<</player>>
<<mom>>Everything in this house is mine to handle. That's what mothers are.<</mom>>
<<player>>That's not a law, mom.<</player>>
<<mom>>Isn't it?<</mom>>
She says it half joking, then sits down anyway, and lets herself lean her shoulder against yours.
<<mom>>You know, when you were born I used to sit with you like this. You'd fall asleep on me and I'd refuse to move for hours.<</mom>>
<<player>>You can still do that, you know.<</player>>
<<mom>>...Oh, sweetheart.<</mom>>
She closes her eyes for a moment. It's the first time all day she's looked relaxed.
<</switch>>
<</if>>
<em>Love increased.</em>

[[Talk more->momtalk2]]
[[Back->momtalkmenu]]
<</if>>
""")

P("gftalk2", r"""
<<if $energy < 10>>
You are too tired to keep talking (need at least 10 energy).
[[Back->gftalkmenu]]
<<else>>
<<silently>>
<<set $energy -= 10>>
<<set $gfLove += 4>>
<<advanceHour>>
<</silently>>
<<if $gfCorruption >= 60 and random(1,100) > 45>>
<<gf>>Can I tell you something horrible?<</gf>>
<<player>>Those are my favorite kind.<</player>>
<<gf>>I've started looking forward to the nights. Not because anything good happens. Because you're there.<</gf>>
She's curled up next to you, picking at the seam of her sleeve.
<<gf>>Does that make me broken? That I can be scared and... want? At the same time?<</gf>>
<<player>>It makes you a person in a nightmare. There's no rulebook.<</player>>
<<gf>>Then stay with me in it. Even the ugly parts.<</gf>>
<<player>>Especially the ugly parts.<</player>>
She hides her face against your shoulder, and her voice comes out muffled and honest.
<<gf>>I love you. I hate how much.<</gf>>
<<elseif $gfLove >= 50 and random(1,100) > 50>>
<<gf>>My dad used to say a man's word is his whole fortune. Then he let the gang take everything and say nothing.<</gf>>
<<player>>Your dad broke. That's different from being a coward.<</player>>
<<gf>>Is it?<</gf>>
<<player>>Yeah. A coward walks away before the breaking. He stayed, and it cost him everything he had. That's not nothing.<</gf>>
She chews on that for a while.
<<gf>>You always find the version of people that's worth defending.<</gf>>
<<player>>Some people are worth defending.<</player>>
<<gf>>You're doing it again.<</gf>>
<<player>>Doing what?<</player>>
<<gf>>Making me feel like the world isn't finished yet.<</gf>>
She leans in and kisses your cheek, quick and embarrassed, then hides a smile in your shoulder.
<<else>>
<<switch random(1,3)>>
<<case 1>>
<<player>>What do you actually want? Not for your family. For you.<</player>>
<<gf>>Nobody's ever asked me that.<</gf>>
She thinks so long that you start to think she can't find an answer.
<<gf>>I want to be boring. I want a boring, small, safe life where the biggest problem is what's for dinner. I want to be someone who never once has to be brave again.<</gf>>
<<player>>You'd be terrible at boring.<</player>>
<<gf>>I'd be amazing at boring. I'd be the best at it. I'd win awards.<</gf>>
She's laughing, and then she isn't, and she wipes her eyes with her sleeve.
<<gf>>You'd be in it, right? The boring life.<</gf>>
<<player>>Somebody has to ruin it.<</player>>
<<gf>>...Yeah. Somebody does.<</gf>>
<<case 2>>
<<player>>You're allowed to be angry, you know.<</player>>
<<gf>>I am angry. All the time. I just don't have anywhere to put it.<</gf>>
<<player>>Put it here. I can take it.<</player>>
<<gf>>You say that. But you already carry your sisters, your mother, the house, this whole block.<</gf>>
<<player>>I can carry one more thing.<</player>>
<<gf>>That's exactly what a man says right before he drops everything.<</gf>>
She's right, and she knows she's right, and she says it gently anyway.
<<gf>>Just... leave a little of yourself for yourself. For me. I like that version.<</gf>>
<<case 3>>
<<player>>Do you ever think about leaving? Just walking out of here?<</player>>
<<gf>>Every single day. And every single day I don't.<</gf>>
<<player>>Why not?<</player>>
<<gf>>Because Liam would follow me into something worse, and mom would stay, and dad would just... sit there. And I'd be the girl who saved herself and lost everyone.<</gf>>
<<player>>Saving yourself isn't a crime either.<</player>>
<<gf>>I know. That's what makes it a choice instead of an excuse.<</gf>>
She looks at you with that steady way she has when she's made up her mind about something.
<<gf>>So I'm choosing to stay. I want you to know it's a choice. Not a weakness.<</gf>>
<<player>>Noted. And respected.<</player>>
<<gf>>Good. Because I'm not going to explain it twice.<</gf>>
<<default>>
<<player>>Everything okay? You look like you're a thousand miles away.<</player>>
<<gf>>I'm counting. Supplies, days, money. It's a whole thing in my head and it never stops.<</gf>>
<<player>>Give me half of it. I'll count with you.<</player>>
<<gf>>You're going to regret offering.<</gf>>
<<player>>Probably. Do it anyway.<</player>>
She pulls out a crumpled notebook covered in tiny, careful numbers, and talks for an hour. You understand maybe a third of it. You listen to all of it.
<<gf>>...and that's why I think we're actually going to be okay. Don't laugh.<</gf>>
<<player>>I'm not laughing.<</player>>
<<gf>>Good. I needed one person to believe me.<</gf>>
<</switch>>
<</if>>
<em>Love increased.</em>

[[Talk more->gftalk2]]
[[Back->gftalkmenu]]
<</if>>
""")

P("nicolecasualtalk2", r"""
<<nicole>>You again. Sit down before I make you.<</nicole>>
<<player>>That a threat or an invitation?<</player>>
She snorts and makes room, which from Nicole is basically a declaration of love.
<<switch random(1,3)>>
<<case 1>>
<<nicole>>Want to know what I actually think about, when it's quiet?<</nicole>>
<<player>>Sure.<</player>>
<<nicole>>Whether I could still do a back handspring. Then I get up and try, and I fall on my ass, and then I think about it again the next night.<</nicole>>
<<player>>Why do you keep trying?<</player>>
<<nicole>>Because the day I stop trying is the day I'm just a girl in a room. I've been that girl. It's boring.<</nicole>>
<<case 2>>
<<nicole>>Tray thinks he broke me. He didn't break me, he just made me quieter.<</nicole>>
<<player>>What's the difference?<</player>>
<<nicole>>The difference is I know exactly what he is now. You can't be tricked by a man you've already seen do the worst thing he can do.<</nicole>>
<<player>>That's a bleak kind of freedom.<</player>>
<<nicole>>It's the only kind this neighborhood hands out.<</nicole>>
<<case 3>>
<<nicole>>You're weird, you know that? You come here, you talk to me like I'm a person, and then you leave and come back like nothing happened.<</nicole>>
<<player>>Would you rather I stopped?<</player>>
<<nicole>>...No.<</nicole>>
She says it flatly, like she's annoyed at herself for the answer.
<<nicole>>Just don't make me like you and then die being brave somewhere. I've done that one already.<</nicole>>
<<default>>
<<nicole>>What do you want, $player?<</nicole>>
<<player>>Nothing. Just checking you're still alive.<</player>>
<<nicole>>...<</nicole>>
She looks at you for a long moment, then looks away.
<<nicole>>You're the only one who asks that like it means something.<</nicole>>
<</switch>>

[[Talk again->nicolecasualtalk2]]
[[Back->nicoletalkmenu]]
""")

P("claracasualtalk2", r"""
<<clara>>Oh! You came back. I was going to make tea but we're out of tea, so I was going to make... hot water.<</clara>>
<<player>>Bold. Adventurous.<</player>>
<<clara>>Don't mock me, I'm doing my best.<</clara>>
<<switch random(1,3)>>
<<case 1>>
<<clara>>Do you think he's coming back? Jack, I mean.<</clara>>
<<player>>I think you shouldn't be waiting for a man to decide your life.<</player>>
<<clara>>That's easy for you to say. You're not the one who has to be alone in a room all day.<</clara>>
<<player>>No. But I am the one who'd come by.<</player>>
She blinks at you, genuinely caught off guard.
<<clara>>...That was nice. That was a nice thing to say. I don't really know what to do with nice things anymore.<</clara>>
<<player>>You could just accept it.<</player>>
<<clara>>Give me a minute. I'm working up to it.<</clara>>
<<case 2>>
<<clara>>I used to think being a housewife was a small life. Now it's the biggest thing I ever had.<</clara>>
<<player>>Small isn't bad.<</player>>
<<clara>>No. Small is safe. Safe is a luxury I didn't know I had until it was gone.<</clara>>
She folds a cloth that's already folded, just to have something to do with her hands.
<<clara>>You know what I miss most? Being expected somewhere. Someone waiting for dinner. It sounds stupid.<</clara>>
<<player>>It doesn't.<</player>>
<<clara>>It does. But thank you for lying.<</clara>>
<<case 3>>
<<clara>>Can I ask you something and you don't laugh?<</clara>>
<<player>>No promises.<</player>>
<<clara>>Do you think I'm stupid? For believing him? For all of it?<</clara>>
<<player>>I think you were lonely, and someone was kind to you. That's not stupidity, that's being human.<</player>>
She looks down at her hands for a long time.
<<clara>>Everyone else in this neighborhood looks at me like a fool. I can feel it when they talk to me.<</clara>>
<<player>>I'm not everyone else.<</player>>
<<clara>>No. You're not. I noticed that the first day.<</clara>>
<<default>>
<<clara>>Sit with me for a bit? You don't have to talk. It's just quiet in here.<</clara>>
You sit. She fusses with the cushion, then leaves it alone and just breathes.
<<clara>>That's the thing about this house. It's only quiet when someone's in it.<</clara>>
<<player>>Then I'll come by more.<</player>>
<<clara>>You say that like it's simple.<</clara>>
<<player>>It is simple. It's just not easy.<</player>>
<<clara>>...You're strange, $player. But a good strange.<</clara>>
<</switch>>

[[Talk again->claracasualtalk2]]
[[Back->claratalkmenu]]
""")

P("cassandracasualtalk2", r"""
<<cassandra>>You're still alive. Noted.<</cassandra>>
<<player>>You sound surprised.<</player>>
<<cassandra>>I sound accurate. Survival in this city is a statistical anomaly, not a virtue.<</cassandra>>
<<switch random(1,3)>>
<<case 1>>
<<cassandra>>You want to know the worst part of all this?<</cassandra>>
<<player>>Enlighten me.<</player>>
<<cassandra>>I was good at my job. I understood the rules that held the world together. And when the world fell apart, I found out the rules were just... a preference.<</cassandra>>
<<player>>So you wrote new ones with Tray.<</player>>
<<cassandra>>I wrote nothing. I watched him eat the old world and I made sure my seat was at the new table.<</cassandra>>
<<player>>That's not the same thing as power.<</player>>
<<cassandra>>No. It isn't. You're smarter than you look.<</cassandra>>
<<case 2>>
<<cassandra>>Nicole likes you. She'd deny it under oath, but she does.<</cassandra>>
<<player>>She's your sister. You worried about her?<</player>>
<<cassandra>>Every hour. But worry without leverage is just weather. So I keep leverage, and I keep her breathing, and I call that love.<</cassandra>>
<<player>>You could try telling her that.<</player>>
<<cassandra>>And then what? She'd have something of mine to hold over me. Don't ever hand someone your neck, $player, even someone you love.<</cassandra>>
<<player>>That's the loneliest advice I've ever heard.<</player>>
<<cassandra>>It's kept me alive.<</cassandra>>
<<case 3>>
<<cassandra>>You come to talk to me. Curious habit.<</cassandra>>
<<player>>Maybe I'm curious about you.<</player>>
<<cassandra>>People are curious about cities on fire too. They still don't move in.<</cassandra>>
<<player>>Maybe I'm not most people.<</player>>
She tilts her head, and for one second the mask slips and there's an actual tired woman underneath.
<<cassandra>>No. You're not. That's why I let you stand there.<</cassandra>>
<<default>>
<<cassandra>>Ask me something difficult. I'm bored.<</cassandra>>
<<player>>Do you regret any of it?<</player>>
<<cassandra>>Yes.<</cassandra>>
<<player>>You answered too fast.<</player>>
<<cassandra>>I've had a lot of time to think. Regret is cheap, though. It costs nothing and changes nothing. Remorse is what happens when you're willing to pay.<</cassandra>>
<<player>>And what would you pay?<</player>>
<<cassandra>>...Ask me again in a year. If we both live that long.<</cassandra>>
<</switch>>

[[Talk again->cassandracasualtalk2]]
[[Back->cassandratalkmenu]]
""")

P("ashleytalk2", r"""
<<ashley>>Oh, it's you. Give me two seconds, I'm not going to cry at a customer.<</ashley>>
She dabs at her eyes, then leans on the counter with the practiced smile of a woman who has decided to be fine out loud.
<<switch random(1,3)>>
<<case 1>>
<<player>>Long shift?<</player>>
<<ashley>>Long life. But the shift is also bad, thank you for asking.<</ashley>>
<<player>>What's the worst part? The customers or the boss?<</player>>
<<ashley>>The boss. He's one of those men who thinks a nice word is a contract.<</ashley>>
<<player>>You want me to have a word with him?<</player>>
<<ashley>>God, no. Then I'd owe you, and I'm already three favors deep in a city that eats people.<</ashley>>
She softens, just slightly, and slides a glass of water towards you.
<<ashley>>But it's nice that you offered. That's... actually nice.<</ashley>>
<<case 2>>
<<player>>You're always here. Don't you ever sleep?<</player>>
<<ashley>>I sleep. Badly. In shifts. With a chair against the door.<</ashley>>
<<player>>That's not sleeping, that's guarding.<</player>>
<<ashley>>On this street they're the same job.<</ashley>>
She wipes the counter and looks at her reflection in the bar, then away.
<<ashley>>You know what I miss? Someone waiting up. Even if they were annoyed about it.<</ashley>>
<<case 3>>
<<player>>Can I tell you something?<</player>>
<<ashley>>Only if it's not a complaint about the beer.<</ashley>>
<<player>>This street would be a lot worse without you in it.<</player>>
She stops, glass halfway to the shelf, and gives you a look like she's checking whether you're making fun of her.
<<ashley>>...You're not very smooth, are you?<</ashley>>
<<player>>Not even slightly.<</player>>
<<ashley>>Good. Smooth men are the ones who take things.<</ashley>>
<<default>>
<<ashley>>You should get out of here before it gets dark. The street changes after the light goes.<</ashley>>
<<player>>You should too.<</player>>
<<ashley>>Someone has to close. And I don't have a house worth locking, so here's where I am.<</ashley>>
She turns back to the bottles, and her voice is quiet but not unkind.
<<ashley>>Be careful, $player. I'd feel stupid if you got yourself hurt.<</ashley>>
<</switch>>

[[Talk more->ashleytalk2]]
[[Back->Bar]]
""")

print("part 1 loaded", len(PASSAGES))


# ==========================================================================
# 1b. SUBMISSION (the MC can be the passive one, male body or transformed)
# ==========================================================================
# Media used below already exists in the build and is already referenced by
# the original game (see: tsgangfuckmenu / tsgangsuck / tsyourroom / fightTsLost /
# gangCaptureSub* / cassandraSub*). No new paths are introduced.

P("subxDoorKnock", r"""
<div class="say">
<img src="img/ai/gangmember.jpg">
<p>Gang member</p>
<p>The knock on your door doesn't wait for an answer.
Two of them fill the doorway — the one with the busted nose, and the tall one who's been watching you all week like a meal he's saving.</p>
</div>
<<silently>>
<<set $subxVisitors += 1>>
<<set $subxLastVisitorDay to $day>>
<</silently>>
<<if not $ts and $subxOutfits is 0>>
<<gangmember>> We talked about this. You keep your mouth shut about our business, you get left alone. But you didn't, did you.<</gangmember>>
<<player>> I didn't say anything to anyone.<</player>>
<<gangmember>> Then why did Tray ask me about it, huh?<</gangmember>>
He steps in without asking. The tall one closes the door behind himself, and the room gets a lot smaller.
<<gangmember>> Maybe you need a reminder about how this street works.<</gangmember>>
<<else>>
<<gangmember>> Look at you. Sitting in here like a little princess waiting for her turn.<</gangmember>>
<<player>> I'm not waiting for anything.<</player>>
<<gangmember>> No? Then why is your door unlocked.<</gangmember>>
He laughs at his own joke. The tall one doesn't laugh, he just looks at you the whole time, and that's worse.
<</if>>
<<subxHook1>>
""")

P("cassandrasubtalk2", r"""
<<cassandra>>You still haven't worked out why I keep you close.<</cassandra>>
<<player>>Enlighten me.<</player>>
<<cassandra>>Because a man who knows he can be made to kneel is the only kind of man who can be trusted with anything.<</cassandra>>
<<switch random(1,3)>>
<<case 1>>
<<cassandra>>The others think power is what you take. It isn't. Power is what someone gives you and then can't take back.<</cassandra>>
<<player>>And what did you give me?<</player>>
<<cassandra>>I gave you a place in my room. That's more than I've given Tray in five years, and he's blood.<</cassandra>>
<<case 2>>
<<cassandra>>You're quiet when I want you quiet. That's a rare quality in a house full of men who think volume is strength.<</cassandra>>
<<player>>Careful. That almost sounded like approval.<</player>>
<<cassandra>>Don't get used to it.<</cassandra>>
<<case 3>>
<<cassandra>>Tray says I should have broken you by now.<</cassandra>>
<<player>>And what do you say?<</player>>
<<cassandra>>I say broken things only work once. Things that kneel by choice work forever.<</cassandra>>
She lets that hang in the air, watching you decide whether to be insulted.
<</switch>>

[[Kneel for her->subxCassandraKneel]]
[[Talk again->cassandrasubtalk2]]
[[Leave->cassandratalkmenu]]
""")

P("subxCassandraKneel", r"""
<<if $energy < 10>>
You're too worn down for this right now.
[[Back->cassandratalkmenu]]
<<else>>
She doesn't tell you to. She just looks at the floor beside her chair, then at you, and waits.
You get down on your knees.
<<silently>>
<<set $energy -= 10>>
<<set $playerCorruption += 5>>
<<advanceHour>>
<</silently>>
<img src="img/others/cassandra/tease.webm" alt="" style="max-width:60%;">
<video src="img/others/cassandra/handjob.webm" autoplay muted loop style="max-width:70%;"></video>
<<cassandra>>Good. Now put your hands behind your back and don't move them, no matter what happens.<</cassandra>>
You do as you're told. She takes her time. Her nails drag along your jaw, then your neck, and she watches your face the whole time like she's reading a page.
<<cassandra>>Look at you. You'd do anything I said right now, wouldn't you.<</cassandra>>
<<player>>...Yes.<</player>>
<<cassandra>>Say it properly.<</cassandra>>
<<player>>Yes. Anything you say.<</player>>
<<cassandra>>That wasn't so hard.<</cassandra>>
She lets you stay there until your knees ache, and the whole time her hand moves slow and deliberate, like she's proving a point rather than doing you a favour.
<video src="img/others/cassandra/cum.webm" autoplay muted loop style="max-width:70%;"></video>
<<cassandra>>Clean yourself up. And remember this the next time you think about being brave in my house.<</cassandra>>
<em>Player corruption increased.</em>
<em>Cassandra will keep using you like this.</em>
<<silently>>
<<set $subxCassandraKneel to true>>
<</silently>>
[[Get up->cassandratalkmenu]]
<</if>>
""")

P("subxMomPunish", r"""
<<if $energy < 10>>
You're too tired for this game right now.
[[Back->momtalkmenu]]
<<else>>
<<silently>>
<<set $energy -= 10>>
<<set $momCorruption += 5>>
<<set $momGangcorr += 3>>
<<advanceHour>>
<</silently>>
<<mom>>Come here. No, don't talk. You've done enough talking for one evening.<</mom>>
She sits on the edge of the bed and points at the floor in front of her, and the worst part is that she doesn't have to raise her voice at all anymore.
<<mom>>I used to worry about what this house was doing to you. Now I just make sure you're not doing it somewhere I can't see.<</mom>>
She hooks a finger in your collar and pulls you down until you're kneeling between her knees.
<img src="img/ava/subevent2.webm" alt="" style="max-width:60%;">
<<mom>>You're going to stay right there and keep your eyes on me while I tell you exactly what a disappointment you've been. And you're going to thank me for it.<</mom>>
<<player>>...Thank you.<</player>>
<<mom>>Hm. Good.<</mom>>
<video src="img/ava/cuckevent1.webm" autoplay muted loop style="max-width:70%;"></video>
She keeps her hand on the back of your head like she's holding a book open. By the end her voice has gone soft again, which somehow stings more than the scolding did.
<<mom>>Go on. Get up. And don't make me do that again.<</mom>>
<em>$namemom's corruption increased.</em>
<<silently>>
<<set $subxMomPunish to true>>
<</silently>>
[[Leave->momtalkmenu]]
<</if>>
""")

P("subxNightVisit", r"""
<div class="say">
<img src="img/ai/ganghqjail2.png">
<p>Gang member</p>
<p>You wake up with his hand over your mouth.
The room is dark, and he's already on the bed, knee between yours, and he smells like the bar and gun oil.</p>
</div>
<<if $playerCorruption >= 60>>
You don't scream. You don't even fight. You just part your legs, slow, like your body answered a question it's been waiting for all week.
<<gangmember>> Look at that. Didn't even have to ask.<</gangmember>>
<<else>>
You twist under his hand, and he lets you, just enough to make it clear how little it would matter.
<<gangmember>> Shhh. This is what you get for being pretty and quiet in a house full of wolves.<</gangmember>>
<</if>>
He flips you over.

<<link "Give in and let him use you">>
<<goto "subxNightVisitGive">>
<</link>>
<<link "Fight him off">>
<<goto "subxNightVisitFight">>
<</link>>
""")

P("subxNightVisitGive", r"""
<<silently>>
<<set $subxLastNightEvent to $day>>
<</silently>>
<img src="img/player/ts/fuckselfcum.webm" alt="" style="max-width:60%;">
He pulls you up by the hips and pushes in with one slow, patient motion, and then he just holds there, letting you feel all of it.
<<gangmember>> Go on. Move. Show me you want it and I'll be nice about the rest.<</gangmember>>
<<if $playerCorruption >= 60>>
You move. You tell yourself it's survival, and then he groans and you push back harder, and that lie doesn't survive contact.
<<player>> ...Please.<</player>>
<<gangmember>> There it is. Say it again.<</gangmember>>
<<else>>
You move because not moving hurts, and the difference between the two stops mattering after a while.
<</if>>
<video src="img/player/ts/tsfuck2.webm" autoplay muted loop style="max-width:60%;"></video>
He finishes inside you and doesn't pull out for a long time after.
<video src="img/player/ts/tsanalcum.webp" alt="" style="max-width:60%;"></video>
<<gangmember>> Same time next week. And put something on the door to dry.<</gangmember>>
<em>Player corruption increased.</em>
<<silently>>
<<set $playerCorruption += 10>>
<<set $gangdom += 3>>
<</silently>>
[[Lie there until morning->hallway]]
""")

P("subxNightVisitFight", r"""
<<silently>>
<<set $subxLastNightEvent to $day>>
<</silently>>
You drive an elbow back into his ribs and he grunts — really grunts — and you get a knee under him.
<<if $playerStrength >= 55>>
The fight is short and ugly and you are not the one who limps out of it. He spits blood on your floor and leaves with a promise in his eyes, and you stand in the dark shaking with your fists still up.
<em>You held your own.</em>
<<silently>>
<<set $playerStrength += 5>>
<<set $gangdom -= 5>>
<<set $energy -= 30>>
<</silently>>
<<else>>
He's stronger. He's been stronger his whole life and you've been strong for about a month. He pins your wrists above your head with one hand, almost bored, and does what he came to do while you curse him the whole way through.
<img src="img/player/ts/tslost4.webp" alt="" style="max-width:60%;">
<video src="img/player/ts/tslost3.webm" autoplay muted loop style="max-width:60%;"></video>
<em>Player corruption increased. Gang dom increased.</em>
<<silently>>
<<set $playerCorruption += 8>>
<<set $gangdom += 5>>
<<set $energy -= 40>>
<<set $strengthbuffDays to 0>>
<<set $playerStrength -= 4>>
<</silently>>
<</if>>
[[Morning->hallway]]
""")

P("subxCouchUse", r"""
The living room smells like spilled beer and other people's sweat. One of them is slouched across the couch, and when you walk in he doesn't move his legs — he just pats his thigh.
<<gangmember>> Come here. You're the entertainment tonight.<</gangmember>>
<<if not $ts and $subxOutfits is 0>>
<<player>> I'm not—<</player>>
<<gangmember>> You're not what? Not in the mood? Say that again and I'll take the mood out of the equation.<</gangmember>>
<</if>>
He pulls you down onto his lap facing him, one hand already working at your belt like he's done this a hundred times, because he has.
<video src="img/others/gang/ts/fuck3.webm" autoplay muted loop style="max-width:60%;"></video>
<<gangmember>> Ride it. And look at me while you do.<</gangmember>>
<<switch random(1,3)>>
<<case 1>>
<<gangmember>> Now tell the room who's letting you sit on this couch.<</gangmember>>
<<if $playerCorruption >= 60>>
<<player>> ...I am.<</player>>
<<gangmember>> Louder.<</gangmember>>
<<player>> I am.<</player>>
The room laughs, warm and awful, and you can't tell anymore which part of you is humiliated and which part is grateful for the attention.
<<else>>
You keep your jaw clenched and he makes you pay for the silence with his hips, slow and mean and endless.
<</if>>
<<case 2>>
<<gangmember>> You look good like this. Almost like you were made for it.<</gangmember>>
<<player>> ...<</player>>
<<gangmember>> Say thank you.<</gangmember>>
<<player>> Thank you.<</player>>
<<gangmember>> There he is. There's the boy who learns fast.<</gangmember>>
<<case 3>>
He tells the others to come closer, and they do, and they take turns deciding what you're for. You stop tracking who's who. It goes on until your legs are shaking and somebody finally decides you've had enough.
<</switch>>
<img src="img/others/gang/ts/tscum1.webp" alt="" style="max-width:60%;">
<em>Player corruption increased greatly. Gang dom increased.</em>
<<silently>>
<<set $playerCorruption += 12>>
<<set $gangdom += 4>>
<<set $energy -= 25>>
<<set $subxCouchUsed to true>>
<<advanceHour>>
<</silently>>
[[Get dressed->Livingroom]]
""")

P("subxGangWager", r"""
<<if $energy < 20>>
You're too drained to be worth betting on.
[[Back->hallway]]
<<else>>
Two of them are arguing about money on the stairs, and they stop when they see you.
<<gangmember>> Perfect timing. We need a tiebreaker.<</gangmember>>
<<player>> I'm not fighting for your entertainment.<</player>>
<<gangmember>> Wasn't offering a fight.<</gangmember>>
He nods at the floor in front of them, and the other one — the quiet one, the one who never blinks — already has his belt open.
<<gangmember>> Whoever he finishes for first wins. And you're going to be very clear about it.<</gangmember>>
<<link "Go along with it">>
<<goto "subxGangWagerGive">>
<</link>>
<<link "Refuse">>
<<goto "subxGangWagerRefuse">>
<</link>>
<</if>>
""")

P("subxGangWagerGive", r"""
<<silently>>
<<set $energy -= 20>>
<<set $playerCorruption += 8>>
<<set $gangdom += 3>>
<<advanceHour>>
<</silently>>
You get down between them and let the wager happen to you.
<video src="img/player/ts/groupbj1.webm" autoplay muted loop style="max-width:60%;"></video>
<video src="img/others/gang/ts/suck1.webp" alt="" style="max-width:60%;"></video>
They argue about the rules for a while. Then they stop arguing and start using you, and neither of them is particularly careful about it.
<<if $playerCorruption >= 60>>
Somewhere in the middle of it you realise you've stopped waiting for it to be over and started chasing the part where they praise you for being good at this.
<<gangmember>> See? Look at him. Best bet I ever won.<</gangmember>>
<<else>>
<<gangmember>> Don't look at me like that. You could have said no to two men twice your size. Technically.<</gangmember>>
<</if>>
<video src="img/player/ts/groupcum1.webm" autoplay muted loop style="max-width:60%;"></video>
<em>Player corruption increased.</em>
[[Get up->hallway]]
""")

P("subxGangWagerRefuse", r"""
<<player>> Do it yourselves. I'm not your coin.<</player>>
The quiet one looks at you for a moment. Then he nods, like you passed a test he didn't tell you about.
<<gangmember>> Huh. Look at that. He's got a spine.<</gangmember>>
<<gangmember>> Fine. Bet's off.<</gangmember>>
They go back to arguing about the money, and the moment passes.
<em>You kept your dignity.</em>
<<silently>>
<<set $subxRefused += 1>>
<<set $playerCorruption -= 3>>
<</silently>>
[[Walk away->hallway]]
""")

P("subxCouchWatch", r"""
You don't walk into the hallway this time. You stop in the shadows by the doorframe and you just... watch.
The light from the living room is the only thing in the house that's still on, and nobody in there is looking at it.
<<if $playerCorruption >= 50>>
You stand there for a long time, hard, listening. You tell yourself you're guarding the house.
<<else>>
You should leave. You know you should leave. You stay anyway, and afterwards you can't name a single good reason why.
<</if>>
<<silently>>
<<set $playerCorruption += 3>>
<<set $subxCouchWatched += 1>>
<<set $subxCouchEvent to false>>
<</silently>>
[[Go to bed->Your room]]
""")

P("subxStreetsWager", r"""
One of them steps into your path and cracks his neck like he's been waiting for the opportunity all afternoon.
<<gangmember>> You owe me. Or you will.<</gangmember>>
<<if $playerStrength >= 55>>
You don't wait for him to finish deciding how to say it. You step in, take the elbow, and put him on his back in the street.
<<gangmember>> ...You're fucking kidding me.<</gangmember>>
<<player>> Walk away.<</player>>
The other one laughs at his friend and they leave, and after that the street remembers you differently.
<em>You won. Gang dom decreased.</em>
<<silently>>
<<set $playerStrength += 5>>
<<set $gangdom -= 8>>
<<set $energy -= 25>>
<</silently>>
<<else>>
He hits you first. Then the other one hits you, and it's more hit than fight after that.
<img src="img/others/gn/beaten1.webm" alt="" style="max-width:60%;">
<<gangmember>> See, that wasn't so bad. Now say thank you for the lesson.<</gangmember>>
<<player>> ...<</player>>
<<gangmember>> He'll learn.<</gangmember>>
<em>Gang dom increased. You lost strength.</em>
<<silently>>
<<set $playerStrength -= 4>>
<<set $gangdom += 6>>
<<set $energy -= 40>>
<<set $playerCorruption += 4>>
<</silently>>
<</if>>
[[Keep walking->Eastside]]
""")

P("subxKneelToTray", r"""
<<tray>> New blood always has the same look in his eyes. Like the street owes him something.<</tray>>
He circles you slowly, and his guards pretend not to be enjoying it.
<<tray>> You want to be useful? Then the first thing you learn is that down here, "no" costs more than "yes".<</tray>>
<<link "Go along with whatever Tray wants">>
<<goto "subxKneelToTrayGive">>
<</link>>
<<link "Stand your ground">>
<<goto "subxKneelToTrayRefuse">>
<</link>>
""")

P("subxKneelToTrayGive", r"""
<<if $energy < 10>>
You can't afford to be this spent in front of Tray. Not right now.
[[Back->trayroom]]
<<else>>
<<silently>>
<<set $energy -= 10>>
<<set $playerCorruption += 8>>
<<set $gangdom += 4>>
<<set $subxKneelTray to true>>
<<advanceHour>>
<</silently>>
<<tray>> Good. So it's not pride. It's just a preference.<</tray>>
He sits and lets you kneel, and the guards take turns being told what you are and having you agree with them — slowly at first, then without pausing at all.
<video src="img/player/ts/groupbj3.webm" autoplay muted loop style="max-width:60%;"></video>
<<tray>> Not bad for a beginner. We'll make something out of you yet.<</tray>>
<<tray>> Something that stays when it's told to.<</tray>>
<em>Gang dom increased. Tray remembers what you are now.</em>
<img src="img/player/ts/groupcum2.gif" alt="" style="max-width:60%;">
[[Fix yourself and leave->trayroom]]
<</if>>
""")

P("subxKneelToTrayRefuse", r"""
<<player>> I came for the job. Not for that.<</player>>
The room goes quiet, and the guards look at Tray instead of at you.
<<tray>> Hm. So you can bite.<</tray>>
He waves a hand.
<<tray>> Fine. You work like everyone else, and you get paid like everyone else. And you remember exactly what you turned down, when you're being paid like everyone else.<</tray>>
<em>Tray respects strength. Gang dom decreased slightly.</em>
<<silently>>
<<set $gangdom -= 3>>
<<set $playerStrength += 2>>
<</silently>>
[[Leave->trayroom]]
""")

P("subxLiamDare", r"""
<<liam>> Okay, don't laugh. This is going to sound weird.<</liam>>
<<player>> Everything about this house sounds weird.<</player>>
<<liam>> Point taken. It's just — the boys have been going on about something for weeks. Something about the bet.<</liam>>
<<player>> What bet?<</player>>
<<liam>> They say there's a way to earn a pass. One week, no jobs, no quota. You just have to... let them pass you around for an evening.<</liam>>
He looks at the floor while he says it, and then, worse, he looks up to see what you think of him for asking.
<<liam>> Not me. They wouldn't take me. But if you went in there, they'd... they'd take you. And it would get us a week.<</liam>>
<<link "Go along with Liam's plan">>
<<goto "subxLiamDareGo">>
<</link>>
<<link "Refuse — you're not a currency">>
<<goto "subxLiamDareNo">>
<</link>>
""")

P("subxLiamDareGo", r"""
<<if $energy < 25>>
You don't have the strength for this tonight. Not the way you need to.
[[Back->liam]]
<<else>>
<<silently>>
<<set $energy -= 25>>
<<set $playerCorruption += 10>>
<<set $gangdom += 4>>
<<set $gnStashMats += 3>>
<<set $subxLiamDareDone to true>>
<<advanceHour>>
<</silently>>
The boys arrange it the way they arrange everything: quickly, loudly, and with too many of them.
<video src="img/player/ts/tsgangbang2.gif" alt="" style="max-width:60%;"></video>
<<if $playerCorruption >= 60>>
You last longer than you thought you would, and you hate how much of it you remember fondly afterwards.
<<else>>
You keep your eyes on the ceiling and count the days down. When it's over, one of them pats your shoulder like a colleague.
<</if>>
<<liam>> ...You did that for us.<</liam>>
<<player>> I did it for the week.<</player>>
<<liam>> Yeah. But also for us. I saw your face.<</liam>>
<em>You earned a week of protection. Liam sub increased.</em>
<<silently>>
<<set $liamsub += 5>>
<<set $protectionWeek += 1>>
<</silently>>
<video src="img/player/ts/tsgangbangcum.webm" autoplay muted loop style="max-width:60%;"></video>
[[Leave->liam]]
<</if>>
""")

P("subxLiamDareNo", r"""
<<player>> I'm not letting them pass me around so we can skip work.<</player>>
<<liam>> I know. I'm sorry. I shouldn't have—<</liam>>
<<player>> You shouldn't have. But you're scared, and I get it. Don't ask me again, and we never talk about it.<</player>>
He nods, relieved and ashamed at once, which is a combination that looks exhausting on him.
<<liam>> ...You're a better friend than I deserve.<</liam>>
<em>Liam's respect for you grew.</em>
<<silently>>
<<set $liamsabotage to true>>
<<set $liamdom += 3>>
<</silently>>
[[Back->liam]]
""")

P("gnraidSub", r"""
The door is already half-open when you realise the noise isn't the wind.
<<gangmember>> Well look at that. The hero of the street, turning up right on time.<</gangmember>>
<<if $playerStrength >= 55>>
You don't give him the speech. You give him the fight, and it's short, and the noise stops.
<<gangmember>> ...He's actually going to be a problem.<</gangmember>>
<em>You drove them off. Gang dom decreased.</em>
<<silently>>
<<set $playerStrength += 4>>
<<set $gangdom -= 6>>
<<set $energy -= 25>>
<</silently>>
<<else>>
He's wearing your strength down before the second minute is over, and then the second one joins in and it stops being a fight.
<img src="img/others/gn/beaten2.webm" alt="" style="max-width:60%;">
<<gangmember>> Since you're here anyway, you can be the rent.<</gangmember>>
<video src="img/player/ts/tslost2.webm" autoplay muted loop style="max-width:60%;"></video>
<<if $playerCorruption >= 60>>
By the end you've stopped fighting the hands on you, and they all notice, and they all laugh.
<<else>>
You bite down on your own arm so you don't make the sounds they want, and they take those too.
<</if>>
<em>Player corruption increased greatly. Gang dom increased.</em>
<<silently>>
<<set $playerCorruption += 10>>
<<set $playerStrength -= 5>>
<<set $gangdom += 8>>
<<set $energy -= 40>>
<</silently>>
<</if>>
[[Pick yourself up->hallway]]
""")

print("part 2 loaded", len(PASSAGES))


# ==========================================================================
# 1c. MENUS / STATE WIDGETS / NEW EVENTS
# ==========================================================================

P("subxW_subxHook1", r"""
<<widget "subxHook1">>

<<silently>>
<<if $subxOutfits >= 1>>
<<set _taken to either("outfit", "dress", "panties", "collar")>>
You're still wearing the things they left you in. The fabric is thin enough that you've stopped pretending it's for warmth.
<<if random(1,100) > 60>>
The short one steps close and pulls at the hem just to watch you react.
<<gangmember>> Look at you. You wear it better than some of the girls on this street.<</gangmember>>
<</if>>
<</if>>
<</silently>>

<<gangmember>> Here's how tonight goes. You want to keep living in this house, you keep being useful. And useful means you do what you're told.<</gangmember>>
<<gangmember>> Now. How do you want to spend the evening?<</gangmember>>

<<subxSexMenu>>
<</widget>>
""")

P("subxNightVisitBuild", r"""

You're half asleep when the floorboard creaks, and the room is already too dark to see who it is.
You know anyway. You've learned the way this house breathes when one of them is in it.
<<gangmember>> Don't turn on the light. Don't get up. Just do what you're told and this stays quick.<</gangmember>>

<<subxSexMenu>>
""")

P("subxOutfitBuild", r"""

<<if $subxOutfits is 0>>
You get maybe three steps out of your room before one of them stops you with a hand on your chest, and there's already something folded over his arm.
<<gangmember>> No. You're not walking around my house like a man.<</gangmember>>
<<player>> This isn't your—<</player>>
<<gangmember>> It is now. Put these on.<</gangmember>>
<<link "Change into what they hand you">>
<<goto "subxOutfitWear">>
<</link>>
<<link "Refuse">>
<<goto "subxOutfitRefuse">>
<</link>>
<<else>>
<<gangmember>> Nice. Our little thing looks presentable for once.<</gangmember>>
<<switch random(1,3)>>
<<case 1>>
<<gangmember>> Turn around. Slowly.<</gangmember>>
You turn. There's a low whistle from the doorway that isn't from him.
<<case 2>>
<<gangmember>> Since you're dressed up, you can be useful in it.<</gangmember>>
He spins you by the shoulder and pushes you toward the couch.
<<case 3>>
<<gangmember>> Say what you're here for.<</gangmember>>
<<player>> ...To be useful.<</player>>
<<gangmember>> Good. Keep wearing it and keep remembering that.<</gangmember>>
<</switch>>
[[Walk past them->hallway]]
<</if>>
""")

P("subxOutfitWear", r"""
You change. The fabric is thinner than it looks, and it sits on you like a question you don't get to refuse to answer.
The moment you come back out they all look up at once, and the room changes temperature.
<<gangmember>> Oh, that's gorgeous. That's actually gorgeous.<</gangmember>>
<<gangmember>> Now we're not hiding him anymore. Now the street knows what he is.<</gangmember>>
<video src="img/player/ts/reveal.webm" autoplay muted loop style="max-width:60%;"></video>
<<silently>>
<<set $subxOutfits += 1>>
<<set $playerCorruption += 8>>
<<set $gangdom += 2>>
<</silently>>
<em>You've been put into something they chose. Player corruption increased.</em>
<<if $ts>>
<<player>> You know I still have a dick, right.<</player>>
<<gangmember>> Yeah. That's what makes it funny.<</gangmember>>
<<else>>
<<player>> This is pathetic. All this over a shirt.<</player>>
<<gangmember>> It's not the shirt, sweetheart. It's the fact that you put it on.<</gangmember>>
<</if>>
<<link "Stand there and let them look">><<subxHook1>><</link>>
""")

P("subxOutfitRefuse", r"""
<<player>> No. I'm not wearing that.<</player>>
The one with the folded clothes doesn't argue. He just steps closer, and when you don't move, he hands the clothes to his friend and rolls up his sleeves like a man settling in for a chore.
<<gangmember>> I was going to be nice about it.<</gangmember>>
<<if $playerStrength >= 55>>
You're ready for him this time. You take the first swing on your own terms and you don't go down, and after a long ugly minute he steps back, breathing hard, and laughs.
<<gangmember>> Fine. Fine. Keep your clothes, tough guy. For now.<</gangmember>>
<em>You held your ground. Gang dom decreased.</em>
<<silently>>
<<set $playerStrength += 3>>
<<set $gangdom -= 4>>
<<set $energy -= 20>>
<</silently>>
<<else>>
He doesn't hit you. It's worse than that — he just pins you against the wall by the throat and holds you there while the other one undresses you, one piece at a time, and then puts their clothes on you while you're choking.
<<gangmember>> There. That wasn't so hard, was it. Now look at yourself.<</gangmember>>
<video src="img/player/ts/undress.webp" alt="" style="max-width:60%;"></video>
<<silently>>
<<set $subxOutfits += 1>>
<<set $playerCorruption += 10>>
<<set $gangdom += 4>>
<<set $playerStrength -= 3>>
<<set $energy -= 25>>
<</silently>>
<em>Player corruption increased greatly.</em>
<</if>>
[[Regain your breath->hallway]]
""")

P("subxSubMenu", r"""

<<subxStatus>>

<<if $subxOutfits is 0>>
<<link "Put on what they left for you">>
<<goto "subxOutfitWear">>
<</link>>
<<else>>
<<link "Change into something even shorter">>
<<goto "subxOutfitMore">>
<</link>>
<</if>>

<<if $subxOutfits >= 1>>
<<link "Offer to serve them properly">>
<<goto "subxCouchUse">>
<</link>>
<<link "Let them put you to use on your knees">>
<<goto "subxGangWager">>
<</link>>
<</if>>

<<if $energy >= 10 and $chaos>>
<<link "Offer yourself to whoever is in the room">>
<<goto "subxCouchUse">>
<</link>>
<</if>>

[[Enough for tonight->Your room]]
""")

P("subxStoryOffer", r"""

<<if $playerCorruption >= 70>>
The knock comes and you're already standing up before you've decided to. Your body knows the schedule better than you do now.
<<gangmember>> Look at this. Didn't even have to knock twice.<</gangmember>>
<<player>> ...You knocked once.<</player>>
<<gangmember>> I know. I was being generous.<</gangmember>>
<<else>>
The knock comes and for a second you consider not opening it.
<<gangmember>> Come on. We know you're in there. We know everything about you now.<</gangmember>>
<</if>>
<<subxDoorEvent>>
""")

P("subxStoryHungry", r"""

<<if $chaos and ($gangdom >= 60 or $talkedtoboss)>>
Someone's hand closes around the back of your neck in the hallway, almost gentle, the way you'd handle something you've already broken in.
<<gangmember>> You've been walking around this house all day looking at everyone like you're starving.<</gangmember>>
<<player>> I'm not—<</player>>
<<gangmember>> You are. It's the only thing anyone in this house talks about now.<</gangmember>>
He turns you around without any particular hurry, because he doesn't need one.
<<subxDoorEvent>>
<<else>>
Nobody in this house is dangerous enough to want anything from you yet. Not like that.
[[Go back->hallway]]
<</if>>
""")

P("subxTouchStart", r"""

<<if $lilsisLocation is "lilsisroom">>
<<lilsis>>You heard them talking about you, right? The men. I know you heard them.<</lilsis>>
<<player>>Lily, I—<</player>>
<<lilsis>>Don't. I've had weeks to think about what I'd say when we got here and I've decided I don't want to be the only one in this house who's still pretending.<</lilsis>>
She steps in close, and there's nothing sisterly in her face at all now, and that's the scariest thing that's happened to you all week.
<<lilsis>>If they can touch me, then so can you. That's what this house does to people. I just got here first.<</lilsis>>

<<link "Let her take the lead">>
<<goto "subxTouchLilsisGive">>
<</link>>
<<link "Stop her">>
<<goto "subxTouchStop">>
<</link>>
<<else>>
<<mom>>Sit down, sweetheart. We need to talk about what's been happening in this house.<</mom>>
<<player>>Mom—<</player>>
<<mom>>I've watched you getting closer to me for weeks. I'm not blind and I'm not stupid, and I'm done pretending I don't see it.<</mom>>
She sets her cup down and looks at you with the flat, patient expression of a woman who has already had this conversation with herself and won.
<<mom>>I'm not saying it's right. I'm saying at this point in this house, right and wrong are luxuries. So what do you want to do?<</mom>>

<<link "Let her take the lead">>
<<goto "subxTouchMomGive">>
<</link>>
<<link "Stop her">>
<<goto "subxTouchStop">>
<</link>>
<</if>>
""")

P("subxTouchStop", r"""
<<player>>No. Not like this.<</player>>
<<if $lilsisLocation is "lilsisroom">>
<<lilsis>>...<</lilsis>>
Her face does something complicated and then settles into something worse: relief.
<<lilsis>>Thank you. I think I was testing something. I don't even know what.<</lilsis>>
<<player>>You don't have to test me. I'm not them.<</player>>
<<lilsis>>I know. That's the only reason I tried.<</lilsis>>
<<silently>>
<<set $lilsisLove += 6>>
<<set $lilsisCorruption -= 3>>
<</silently>>
<em>Love increased. $namelilsis's corruption decreased slightly.</em>
<<else>>
<<mom>>Good. That's the right answer.<</mom>>
She looks at her hands for a moment, and something in her shoulders lets go.
<<mom>>I don't know what I'd have done if you'd said yes. I don't think I'd have liked myself afterwards.<</mom>>
<<player>>Then we won't do it.<</player>>
<<mom>>You're a better man than this house deserves, sweetheart.<</mom>>
<<silently>>
<<set $momLove += 6>>
<<set $momCorruption -= 3>>
<</silently>>
<em>Love increased. $namemom's corruption decreased slightly.</em>
<</if>>
[[Back->lilsistalkmenu]]
""")

P("subxTouchLilsisGive", r"""
<<if $energy < 15>>
You're too tired to keep up with her right now.
[[Back->lilsistalkmenu]]
<<else>>
<<silently>>
<<set $energy -= 15>>
<<set $lilsisLove += 10>>
<<set $lilsisCorruption += 12>>
<<set $playerCorruption += 5>>
<<advanceHour>>
<</silently>>
<<lilsis>>I thought about this every night this week. That's the embarrassing part.<</lilsis>>
<<player>>You and me both.<</player>>
<<lilsis>>Good. Then neither of us has to be the strong one.<</lilsis>>
She kisses you first, and it's careful until it isn't, and then her hands are under your shirt and she's pushing you back onto her bed with a confidence that's still brand new and already dangerous.
<img src="img/daisy/ridingend.webm" alt="" style="max-width:60%;">
<video src="img/daisy/fuck3.webm" autoplay muted loop style="max-width:60%;"></video>
<<if $lilsisCorruption >= 70>>
<<lilsis>>Tell me what they'd do to you. Say it out loud. I want to know what the house did to you while I wasn't looking.<</lilsis>>
You tell her. She listens to all of it, and where she should be horrified she just pulls you closer.
<<else>>
<<lilsis>>I'm not that girl yet. But I want to be. For you.<</lilsis>>
<</if>>
<video src="img/daisy/facial.webm" autoplay muted loop style="max-width:50%;"></video>
Afterwards she lies with her head on your chest, and her voice is small again.
<<lilsis>>Don't tell mom. Or Kendra. Or anyone.<</lilsis>>
<<player>>Never.<</player>>
<<lilsis>>Good. Because I don't regret it and I want to keep it without anyone stamping it.<</lilsis>>
<img src="img/daisy/cum.gif" alt="" style="max-width:50%;">
<em>Love and corruption increased greatly.</em>
<<silently>>
<<set $subxTouchGirls += 1>>
<</silently>>
[[Leave->lilsistalkmenu]]
<</if>>
""")

P("subxTouchMomGive", r"""
<<if $energy < 15>>
You're too tired for this conversation tonight.
[[Back->momtalkmenu]]
<<else>>
<<silently>>
<<set $energy -= 15>>
<<set $momLove += 8>>
<<set $momCorruption += 12>>
<<set $momGangcorr += 4>>
<<set $playerCorruption += 5>>
<<advanceHour>>
<</silently>>
<<mom>>I'm going to say one thing and then I'm not going to talk about it again. I don't love you like that. I don't think I ever could.<</mom>>
<<player>>Then what—<</player>>
<<mom>>I'm lonely, and I'm used up, and in this house the only warm thing left is a man who still looks at me like he sees me. So let me have that. And don't make it mean more than it does.<</mom>>
<video src="img/ava/fuck2.webm" autoplay muted loop style="max-width:60%;"></video>
It's not tender. It's desperate and quiet and neither of you looks at the other's face until it's done.
<<if $momGangcorr >= 70>>
<<mom>>You're better at this than the others. I hate that I know that.<</mom>>
<<else>>
<<mom>>We're never going to talk about this. Not once. Understood?<</mom>>
<<player>>Understood.<</player>>
<</if>>
<video src="img/ava/cum3.webm" autoplay muted loop style="max-width:50%;"></video>
<em>Corruption increased greatly.</em>
<<silently>>
<<set $subxTouchGirls += 1>>
<</silently>>
[[Leave->momtalkmenu]]
<</if>>
""")

P("subxTradeStart", r"""

He's been watching you from the doorway for a while before he says anything, which is a skill Tray's men have all learned.
<<gangmember>> I'll make you a deal. You go home and stay there for a week, and I'll make sure the rest of them leave your things alone.<</gangmember>>
<<player>>That's the deal?<</player>>
<<gangmember>>That's the deal. Assuming you can convince me you're worth the courtesy.<</gangmember>>
[[Kneel and convince him->subxTradeGive]]
[[Tell him to get out of your way->subxTradeDeny]]
""")

P("subxTradeGive", r"""
<<if $energy < 20>>
You don't have the strength to play this game tonight.
[[Back->hallway]]
<<else>>
<<silently>>
<<set $energy -= 20>>
<<set $playerCorruption += 8>>
<<set $gangdom += 3>>
<<set $protectionWeek += 1>>
<<advanceHour>>
<</silently>>
You get down. He doesn't even look pleased about it — he looks satisfied, which is worse, and he puts a hand in your hair like he's saving his place in a book.
<video src="img/others/gang/ts/suck2.webp" alt="" style="max-width:60%;"></video>
<video src="img/others/gang/ts/stroke1.webm" autoplay muted loop style="max-width:50%;"></video>
<<gangmember>> Good. Now the next time I ask, you'll do it faster.<</gangmember>>
<<if $playerCorruption >= 60>>
You do it fast, and you do it well, and some part of you that used to keep score stopped keeping score.
<<else>>
You do it because the week is worth more than your pride, and you tell yourself that the whole time.
<</if>>
<video src="img/others/gang/ts/cum1.webp" alt="" style="max-width:60%;"></video>
<em>You bought a week of peace. Player corruption increased.</em>
[[Leave->hallway]]
<</if>>
""")

P("subxTradeDeny", r"""
<<player>> I'm not buying anything from a man who lives off this street.<</player>>
<<gangmember>>Hm. You've got a mouth on you.<</gangmember>>
He looks at you for a moment longer than comfortable — measuring, not angry.
<<gangmember>>The deal stands anyway. I like men who tell me no. Makes the ones who say yes mean more.<</gangmember>>
He walks off. Nobody follows you home that night.
<em>You kept your terms. Gang dom decreased.</em>
<<silently>>
<<set $gangdom -= 3>>
<<set $subxRefused += 1>>
<</silently>>
[[Walk away->hallway]]
""")

P("subxOutfitMore", r"""
<<if $energy < 5>>
You're too exhausted to bother.
<<link "Back">><<goto "subxSubMenu">><</link>>
<<else>>
<<silently>>
<<set $energy -= 5>>
<<set $subxOutfits += 1>>
<<set $playerCorruption += 5>>
<<set $gangdom += 1>>
<</silently>>
You get changed into something shorter. There's less of it, and it makes a louder statement, and the person in the mirror looks like a stranger who is holding something over you.
<<switch random(1,4)>>
<<case 1>>
<video src="img/others/gang/ts/tease.gif" autoplay muted loop style="max-width:50%;"></video>
<<case 2>>
<img src="img/player/ts/flash4.gif" alt="" style="max-width:50%;">
<<case 3>>
<video src="img/player/ts/reveal.webm" autoplay muted loop style="max-width:50%;"></video>
<<case 4>>
<img src="img/player/ts/body2.webp" alt="" style="max-width:50%;">
<</switch>>
<<if $ts>>
<<player>>At least it fits.<</player>>
<<else>>
<<player>>I look ridiculous.<</player>>
<<gangmember>>You look like ours. That's not the same as ridiculous.<</gangmember>>
<</if>>
<em>Player corruption increased.</em>
<<link "Step back out">><<goto "subxSubMenu">><</link>>
<</if>>
""")

print("part 3 loaded", len(PASSAGES))


# ==========================================================================
# 1d. WIDGETS  (state, sex menu, door event, hooks, clamping)
# ==========================================================================

P("subxWidgets", r"""
<<widget "subxStatus">>
<<nobr>>
<div class="say">
<img src="img/player/ts/portrait.png">
<p>What you've become</p>
<p>
<<if $subxOutfits is 0>>You are still dressed as yourself.<</if>>
<<if $subxOutfits is 1>>You are wearing what they chose for you.<</if>>
<<if $subxOutfits >= 2>>You are wearing something even shorter than what they chose. They approve loudly.<</if>>
<</p>
<p>
Visits: <<print $subxVisits>> | Times you were used: <<print $subxTaken>>
<<if $protectionWeek > 0>> | Weeks bought: <<print $protectionWeek>><</if>>
</p>
</div>
<</nobr>>
<</widget>>

<<widget "subxClamp">>
<<if $subxVisits < 0>><<set $subxVisits = 0>><</if>>
<<if $subxTaken < 0>><<set $subxTaken = 0>><</if>>
<<if $subxOutfits < 0>><<set $subxOutfits = 0>><</if>>
<<if $subxOutfits > 5>><<set $subxOutfits = 5>><</if>>
<<if $subxRefused < 0>><<set $subxRefused = 0>><</if>>
<<if $protectionWeek < 0>><<set $protectionWeek = 0>><</if>>
<</widget>>

<<widget "subxSexMenu">>
<<if $energy < 15>>
You're too spent for this. They notice, and they don't care.
<<silently>>
<<set $subxTaken += 1>>
<<set $playerCorruption += 4>>
<<set $gangdom += 2>>
<<set $energy = 0>>
<</silently>>
They use you anyway, quick and bored, and leave you where you are.

[[Get up when you can->hallway]]
<<else>>
<<link "Kneel and take it in your mouth">>
<<goto "subxSexOral">>
<</link>>
<<link "Bend over and let them use you">>
<<goto "subxSexBehind">>
<</link>>
<<link "Ride one of them">>
<<goto "subxSexRide">>
<</link>>
<<if $playerCorruption >= 40>>
<<link "Take both of them">>
<<goto "subxSexGroup">>
<</link>>
<</if>>
<<link "Refuse and take the beating">>
<<goto "subxSexRefuse">>
<</link>>
<</if>>
<</widget>>

<<widget "subxDoorEvent">>
<<set _roll to random(1,100)>>
<<if _roll <= 35>>
<<goto "subxDoorOral">>
<<elseif _roll <= 65>>
<<goto "subxDoorBehind">>
<<elseif _roll <= 85>>
<<goto "subxDoorRide">>
<<else>>
<<goto "subxDoorGroup">>
<</if>>
<</widget>>

<<widget "subxHook">>
<<silently>>
<<subxClamp>>
<</silently>>
<<if $playerhome and not $eventLock and $period is "Night" and not $chaos and $playerCorruption >= 20 and $subxLastNightEvent isnot $day and random(1,100) <= 30>>
<<set $subxLastNightEvent to $day>>
<<goto "subxNightVisitBuild">>
<</if>>
<</widget>>

<<widget "subxHookHall">>
<<if not $eventLock and $chaos and $subxOutfits is 0 and $gangdom >= 35 and random(1,100) > 80>>
<<set $eventLock to true>>
<<goto "subxOutfitBuild">>
<<elseif not $eventLock and $chaos and $gangdom >= 65 and $playerCorruption >= 55 and random(1,100) > 92>>
<<set $eventLock to true>>
<<goto "subxStoryHungry">>
<<elseif not $eventLock and $chaos and $gangdom >= 50 and $playerCorruption >= 30 and random(1,100) > 88>>
<<set $eventLock to true>>
<<goto "subxHallGrab">>
<</if>>
<</widget>>

<<widget "subxBarExtra">>
<<if $playerCorruption >= 30 and $gangdom >= 40 and random(1,100) > 85>>
A man by the bar shoulder-checks you on his way past, then stops, then turns around.
<<gangmember>>Wait. You're the one from the house on the corner.<</gangmember>>
<<link "Deal with him">><<goto "subxTradeStart">><</link>>
<<elseif $bigsisLocation is "Bar" and $bigsisGangcorr >= 60 and random(1,100) > 80>>
You spot $namebigsis across the bar, and she sees you see her, and she doesn't stop what she's doing.
<<bigsis>>Don't stand there watching me. Sit down or get out.<</bigsis>>
[[Sit down->barhangout]]
<</if>>
<</widget>>
""")

P("subxSexOral", r"""
<<silently>>
<<set $energy -= 15>>
<<set $playerCorruption += 6>>
<<set $gangdom += 2>>
<<set $subxTaken += 1>>
<<advanceHour>>
<</silently>>
You get down on your knees without being told twice, which is a habit now.
<<if not $ts>>
You still have your dick, still look like the man of this house, and none of that matters in here. On your knees, that's all they see.
<</if>>
<video src="img/others/gang/ts/bj1.webm" autoplay muted loop style="max-width:60%;"></video>
<<if $ts>>
He looks down at you the whole time, at the tits and the lips and the cock between them that he's decided he's in charge of.
<<else>>
He looks down at you the whole time, and he talks about you to the other one like you're not the one on the floor.
<</if>>
<<gangmember>> That's it. Take it all the way down. Don't make me hold your head.<</gangmember>>
You don't make him. He holds it anyway.
<img src="img/others/gang/ts/suck4.webp" alt="" style="max-width:60%;">
<video src="img/others/gang/ts/tscum2.gif" autoplay muted loop style="max-width:50%;"></video>
<<if $playerCorruption >= 60>>
You swallow before he's finished telling you to, and he laughs like you've told a joke he likes.
<<gangmember>> You're getting good at that. I'd say I'm proud, but that would mean I care.<</gangmember>>
<<else>>
You pull back and he lets you, this time, and you wipe your mouth with your sleeve while he buckles up like nothing happened.
<</if>>
<em>Player corruption increased.</em>
[[Get up->hallway]]
""")

P("subxSexBehind", r"""
<<silently>>
<<set $energy -= 20>>
<<set $playerCorruption += 8>>
<<set $gangdom += 3>>
<<set $subxTaken += 1>>
<<advanceHour>>
<</silently>>
He turns you around with a hand between your shoulders and bends you over the back of the couch.
<<if not $ts>>
Nobody in this house cares that you're built like a man. The street decides what a body is for, and yours has been decided.
<</if>>
<video src="img/player/ts/tsfuck2.webm" autoplay muted loop style="max-width:60%;"></video>
<<gangmember>> Spread your legs. Wider. There. Now stay exactly like that.<</gangmember>>
<video src="img/player/ts/tsfuck4.webp" alt="" style="max-width:50%;"></video>
<<if $playerCorruption >= 60>>
You push back into the first thrust without meaning to, and he notices immediately and doesn't stop pointing it out.
<<gangmember>> See, that's what I like about you. You cost me nothing to break.<</gangmember>>
<<else>>
You hold onto the couch and count. He takes his time, because he can.
<</if>>
<video src="img/player/ts/tsanalcum.webp" alt="" style="max-width:50%;"></video>
He pulls out and leaves you there, and the other one takes his place before you've finished shaking.
<video src="img/player/ts/tscum4.webp" alt="" style="max-width:50%;"></video>
<em>Player corruption increased greatly.</em>
[[Get dressed->hallway]]
""")

P("subxSexRide", r"""
<<silently>>
<<set $energy -= 20>>
<<set $playerCorruption += 8>>
<<set $gangdom += 3>>
<<set $subxTaken += 1>>
<<advanceHour>>
<</silently>>
He sits down and pats his lap, and you climb onto it because there's a version of this where you choose how it goes and that's the only power left on the table.
<video src="img/player/ts/tsride.webm" autoplay muted loop style="max-width:60%;"></video>
<<gangmember>> Look at you. Moving like you want it.<</gangmember>>
<<if $playerCorruption >= 60>>
<<player>> Maybe I do.<</player>>
<<gangmember>> Say it again and I'll let you finish.<</gangmember>>
You say it again. Twice. It gets easier every time, and that's the part that keeps you up at night.
<<else>>
<<player>> I'm moving so this ends sooner.<</player>>
<<gangmember>> Whatever helps you sleep, sweetheart.<</gangmember>>
<</if>>
<img src="img/player/ts/tsfuck5.webp" alt="" style="max-width:55%;">
He finishes with a hand wrapped in your hair, and then he keeps you there a minute longer just to make sure you understood the arrangement.
<img src="img/player/ts/tsfuckcum.webp" alt="" style="max-width:55%;">
<em>Player corruption increased.</em>
[[Get off him->hallway]]
""")

P("subxSexGroup", r"""
<<silently>>
<<set $energy -= 30>>
<<set $playerCorruption += 12>>
<<set $gangdom += 5>>
<<set $subxTaken += 1>>
<<advanceHour>>
<</silently>>
They don't discuss it. One of them takes your mouth and the other takes the rest, and the whole thing has the easy rhythm of men who have done this to other people in this room.
<video src="img/player/ts/tsgangbang2.gif" alt="" style="max-width:60%;"></video>
<<if $playerCorruption >= 60>>
You stop being able to tell which of them is which, and a part of you that should be screaming goes quiet and warm and grateful.
<<else>>
You keep your eyes closed and go somewhere else. It works, mostly.
<</if>>
<video src="img/player/ts/groupbj1.webm" autoplay muted loop style="max-width:55%;"></video>
<<if $playerCorruption >= 80>>
<<gangmember>> Next time you don't have to wait to be asked, do you.<</gangmember>>
<<player>> ...No.<</player>>
<<gangmember>> Good boy.<</gangmember>>
<</if>>
<video src="img/player/ts/tsgangbangcum.webm" autoplay muted loop style="max-width:55%;"></video>
<em>Player corruption increased greatly. Gang dom increased.</em>
[[Crawl out->hallway]]
""")

P("subxSexRefuse", r"""
<<player>> No. Not tonight.<</player>>
<<gangmember>> You don't get to decide that anymore.<</gangmember>>
<<if $playerStrength >= 60>>
You put your shoulder into his chest and he goes into the doorframe. The other one grabs your arm and you twist out of it and get to the hallway before they decide whether it's worth chasing you.
<<gangmember>> Run then! You'll come back! Everyone comes back!<</gangmember>>
<em>You got away. Gang dom decreased.</em>
<<silently>>
<<set $playerStrength += 4>>
<<set $gangdom -= 5>>
<<set $energy -= 25>>
<<set $subxRefused += 1>>
<<set $eventLock to false>>
<</silently>>
[[Go to your room->Your room]]
<<else>>
He hits you once, and the floor comes up fast.
<img src="img/others/gn/beaten1.webm" alt="" style="max-width:55%;">
<<gangmember>> Try that again and I'll be less gentle.<</gangmember>>
They leave you there, which is its own kind of insult, and you lie on the floor for a long time listening to the house.
<em>You lost strength.</em>
<<silently>>
<<set $playerStrength -= 5>>
<<set $gangdom += 5>>
<<set $energy -= 35>>
<<set $playerCorruption += 4>>
<<set $eventLock to false>>
<</silently>>
[[Drag yourself to bed->Your room]]
<</if>>
""")

P("subxDoorOral", r"""
He walks in, sits on the chair by the door, and unzips without saying a word. The other one leans on the wall and watches with his arms crossed.
You know what's expected. You've known since the first knock.
<<silently>>
<<set $subxTaken += 1>>
<<set $playerCorruption += 8>>
<<set $gangdom += 3>>
<<set $energy -= 15>>
<</silently>>
<video src="img/player/ts/tsbj3.webm" autoplay muted loop style="max-width:60%;"></video>
<<gangmember>> Start slow. I want to enjoy the part where you're still pretending you don't know what you're doing.<</gangmember>>
<img src="img/player/ts/takenbj.webp" alt="" style="max-width:55%;">
<<if $playerCorruption >= 60>>
<<gangmember>> You're not even pretending anymore, are you.<</gangmember>>
<<player>> ...No.<</player>>
<<gangmember>> No, you're not. Look at me when you answer.<</gangmember>>
<<else>>
<<gangmember>> Every man in this house thinks he's the first one to break you. They're all wrong. But they all get a turn.<</gangmember>>
<</if>>
<video src="img/player/ts/bj2.webm" autoplay muted loop style="max-width:55%;"></video>
<img src="img/player/ts/mouthcum2.webm" alt="" style="max-width:50%;">
He finishes in your mouth and pats your cheek like you did a decent job on a chore.
<<gangmember>> Same time next week. And put something on the door to dry.<</gangmember>>
<em>Player corruption increased.</em>
[[Sit on the bed and breathe->Your room]]
""")

P("subxDoorBehind", r"""
No words this time. He turns you around with a hand on your hip and pushes you face-down onto the bed, and the other one closes the door so the sound doesn't carry.
<<silently>>
<<set $subxTaken += 1>>
<<set $playerCorruption += 10>>
<<set $gangdom += 4>>
<<set $energy -= 20>>
<</silently>>
<img src="img/player/ts/tsfuck4.webp" alt="" style="max-width:55%;">
He isn't rough because he's angry. He's rough because he doesn't have to be careful, and that distinction stops meaning anything about a minute in.
<video src="img/player/ts/tsfuck2.webm" autoplay muted loop style="max-width:60%;"></video>
<<if $playerCorruption >= 60>>
You bury your face in the blanket so they don't hear you ask for it. They hear you ask for it.
<<gangmember>> There it is. That's the boy from last month, remember him? He's not here anymore.<</gangmember>>
<<else>>
<<gangmember>> Say thank you when I'm done. That's the only rule.<</gangmember>>
<<player>> ...Thank you.<</player>>
<</if>>
<img src="img/player/ts/tsanalcum.webp" alt="" style="max-width:50%;">
<em>Player corruption increased greatly.</em>
[[Lie there->Your room]]
""")

P("subxDoorRide", r"""
They pull you up onto the bed and arrange you between them without much discussion, which is somehow worse than cruelty because it means they've done this enough times to have a system.
<<silently>>
<<set $subxTaken += 1>>
<<set $playerCorruption += 10>>
<<set $gangdom += 4>>
<<set $energy -= 20>>
<</silently>>
<<gangmember>> You ride him. I'll be behind you. And if you stop moving, we start over.<</gangmember>>
<video src="img/player/ts/tsride.webm" autoplay muted loop style="max-width:60%;"></video>
<<if $playerCorruption >= 60>>
You don't stop moving. You don't want to stop moving, and they can tell, and the tall one leans down and says something in your ear that you'll be hearing for weeks.
<<else>>
You stop moving once, on purpose, a small rebellion. They start over. It takes a long time.
<</if>>
<video src="img/player/ts/fuckselfcum.webm" autoplay muted loop style="max-width:50%;"></video>
<<gangmember>> There he is. All used up and still grateful.<</gangmember>>
<em>Player corruption increased greatly.</em>
[[Pass out->Your room]]
""")

P("subxDoorGroup", r"""
More of them than last time. You hear the door, then the belt, then the laughing, and by the time anyone touches you your hands are already folded behind your back because that's what the house has taught you.
<<silently>>
<<set $subxTaken += 1>>
<<set $playerCorruption += 15>>
<<set $gangdom += 6>>
<<set $energy -= 30>>
<</silently>>
<video src="img/player/ts/tsgangbang2.gif" alt="" style="max-width:60%;"></video>
<<gangmember>> Everyone gets a turn tonight. Including the new one. Show him how it's done.<</gangmember>>
<<if $playerCorruption >= 60>>
You show him. You are so good at it now that it takes you a while to notice that being good at it has stopped feeling like a punishment.
<<else>>
You do what you're told. Somewhere in the middle of it you start counting the men instead of the minutes, because the number is smaller and it helps.
<</if>>
<video src="img/player/ts/groupcum1.webm" autoplay muted loop style="max-width:55%;"></video>
<img src="img/player/ts/gangcum.webm" alt="" style="max-width:50%;">
<<gangmember>> Look at that. Like he was made for the house.<</gangmember>>
<em>Player corruption increased greatly. Gang dom increased.</em>
<<silently>>
<<set $subxGroupMark to true>>
<</silently>>
[[Fall asleep->Your room]]
""")

P("subxHallGrab", r"""
<<silently>>
<<set $eventLock to true>>
<</silently>>
You're halfway down the hallway when a hand closes around the back of your neck and steers you into the wall, gently, the way you'd handle something you'd already broken in.
<<gangmember>> You've been walking around this house all day looking at everyone like you're starving. It's distracting.<</gangmember>>
<<player>> I'm not—<</player>>
<<gangmember>> You are. And I'm in a good mood, so you get to choose how this happens.<</gangmember>>
[[Get on your knees for him->subxSexOral]]
[[Let him bend you over the wall->subxHWall]]
[[Fight him off->subxSexRefuse]]
""")

P("subxHWall", r"""
<<silently>>
<<set $energy -= 20>>
<<set $playerCorruption += 9>>
<<set $gangdom += 3>>
<<set $subxTaken += 1>>
<<set $eventLock to false>>
<<advanceHour>>
<</silently>>
He pulls your belt loose with one hand and keeps the other on your neck, and the hallway is narrow enough that anyone walking past would have to step over you.
<video src="img/player/ts/hallway.mp4" autoplay muted loop style="max-width:55%;"></video>
<<if $playerCorruption >= 60>>
Someone does walk past. You don't stop. Neither does he, and the person who passed just says something filthy and keeps walking.
<<else>>
Someone does walk past, and you shut your eyes so hard it hurts, and he tells you not to bother because they all know already.
<</if>>
<img src="img/player/ts/tscum4.webp" alt="" style="max-width:50%;">
<<gangmember>> Back to whatever you were doing.<</gangmember>>
<em>Player corruption increased.</em>
[[Fix your clothes->hallway]]
""")

P("subxDoorBuild", r"""

<<if $energy < 20>>
You're too tired to do anything but sit and wait for tonight to be over.
[[Back->Your room]]
<<else>>
<<if $subxOutfits is 0>>
You wait. It's the waiting that's the worst part, because you've started to know exactly which hour they come.
<</if>>
<<subxDoorEvent>>
<</if>>
""")

print("part 4 loaded", len(PASSAGES))


# ==========================================================================
# 1e. A FEW MORE SCENES (family & hooks support)
# ==========================================================================

P("subxKneelBigsis", r"""
<<if $energy < 10>>
You're too worn out for her games tonight.
[[Back->bigsistalkmenu]]
<<else>>
<<silently>>
<<set $energy -= 10>>
<<set $bigsisCorruption += 4>>
<<set $bigsisGangcorr += 3>>
<<set $playerCorruption += 4>>
<<advanceHour>>
<</silently>>
<<bigsis>>Sit. No — not there. On the floor.<</bigsis>>
You sit on the floor. She takes her time about it: crossing her legs, leaning back, letting you wait until the waiting is its own answer.
<<bigsis>>You know what I figured out? Everybody in this house kneels for something. The gang, the rent, me. So don't look at me like I'm the one doing something wrong.<</bigsis>>
<<player>>I'm not.<</player>>
<<bigsis>>No. You're not. That's exactly the problem.<</bigsis>>
<video src="img/angel/titdropcuck2.webm" autoplay muted loop style="max-width:60%;"></video>
<<bigsis>>Look up. Now tell me what you want, and be honest, because I'll know.<</bigsis>>
<<if $playerCorruption >= 60>>
<<player>>...You. Whatever you'll give me.<</player>>
<<bigsis>>Hah. There it is. That took less time than I thought it would.<</bigsis>>
<<else>>
<<player>>I want you to stop treating me like the furniture.<</player>>
<<bigsis>>Oh, sweetheart. The furniture doesn't get to ask for things either.<</bigsis>>
<</if>>
<video src="img/angel/hornytalk.webm" autoplay muted loop style="max-width:55%;"></video>
She lets you stay there until she's bored, and then she sends you out with a pat on the head that lands somewhere between affection and insult.
<em>$namebigsis's corruption increased. Player corruption increased.</em>
<<silently>>
<<set $subxBigsisKneel to true>>
<</silently>>
[[Get up->bigsistalkmenu]]
<</if>>
""")

P("subxWidgets2", r"""
<<widget "subxStreetHook">>
<<if not $eventLock and $badNeighborhoodUnlocked and $gangdom >= 40 and $playerCorruption >= 25 and $period isnot "Night" and random(1,100) >= 88>>
<<set $eventLock to true>>
<<goto "subxStreetsWager">>
<</if>>
<</widget>>

<<widget "subxCouchHook">>
<<if $chaos and $gangdom >= 40 and $playerCorruption >= 30 and not $eventLock and random(1,100) > 70>>
<<linkreplace "Someone is using the couch">>
<<if $playerCorruption >= 55>>
You stop in the doorway. You know exactly what's happening in there and you still don't walk away.
<<else>>
You catch a glimpse of the living room and immediately wish you hadn't.
<</if>>
[[Watch->subxCouchWatch]] | [[Step in->subxCouchUse]]
<</linkreplace>>
<</if>>
<</widget>>

<<widget "subxRoomExtra">>
<<if $chaos and $gangdom >= 40>>
<<link "Look at what you've become">><<goto "subxSubMenu">><</link>>
<<link "Sit up and wait for them">><<goto "subxStoryOffer">><</link>>
<<elseif $subxOutfits >= 1>>
<<link "Look at what you've become">><<goto "subxSubMenu">><</link>>
<<if $playerCorruption >= 20>>
<<link "Sit in the dark and listen to the house">><<goto "subxDoorBuild">><</link>>
<</if>>
<<elseif $playerCorruption >= 20>>
<<link "Sit in the dark and listen to the house">><<goto "subxDoorBuild">><</link>>
<</if>>
<</widget>>
""")

print("part 5 loaded", len(PASSAGES))



# ==========================================================================
# 2. HOOKS INTO EXISTING PASSAGES
# ==========================================================================
# Each entry: passage name -> list of (anchor_text, insert_after, marker_id)
# anchor_text must appear exactly once in the original passage.
HOOKS = [
    # --- extra talk options: deepen the "Talk" button --------------------
    ("lilsistalkmenu",
     [('[[Leave->hallway]]',
       '<<link "Talk about what she really thinks">><<if $lilsisCorruption >= 20>>\n'
       '<<goto "subxTouchStart">>\n'
       '<<else>>\n'
       '<<goto "lilsistalk2">>\n'
       '<</if>><</link>>\n'
       '<<link "Keep talking (deeper)">><<goto "lilsistalk2">><</link>>\n',
       'lilsistalkmenu-extra-before')]),

    ("bigsistalkmenu",
     [('[[Leave->hallway]]',
       '<<if $bigsisCorruption >= 55>>\n'
       '<<link "Kneel for her">><<goto "subxKneelBigsis">><</link>>\n'
       '<</if>>\n'
       '<<link "Keep talking (deeper)">><<goto "bigsistalk2">><</link>>\n',
       'bigsistalkmenu-extra-before')]),

    ("momtalkmenu",
     [('[[Leave->hallway]]',
       '<<if $momGangcorr >= 55>>\n'
       '<<link "Let her put you in your place">><<goto "subxMomPunish">><</link>>\n'
       '<</if>>\n'
       '<<if $momCorruption >= 20 and $momCorruption < 85>>\n'
       '<<link "Talk about the two of you">><<goto "subxTouchStart">><</link>>\n'
       '<</if>>\n'
       '<<link "Keep talking (deeper)">><<goto "momtalk2">><</link>>\n',
       'momtalkmenu-extra-before')]),

    ("gftalkmenu",
     [('[[Leave->gnhallway]]',
       '<<link "Keep talking (deeper)">><<goto "gftalk2">><</link>>\n',
       'gftalkmenu-extra-before')]),

    ("nicoletalkmenu",
     [('[[Leave->hallway]]',
       '[[Keep talking->nicolecasualtalk2]]\n',
       'nicoletalkmenu-extra-before')]),

    ("claratalkmenu",
     [('[[Leave->hallway]]',
       '[[Keep talking->claracasualtalk2]]\n',
       'claratalkmenu-extra-before')]),

    ("cassandratalkmenu",
     [('[[Leave->hallway]]',
       '[[Keep talking->cassandracasualtalk2]]\n'
       '[[Why does she keep you close?->cassandrasubtalk2]]\n',
       'cassandratalkmenu-extra-before')]),

    ("ashleyTalk",
     [('[[Okay->Bar]]',
       '[[Keep talking->ashleytalk2]]\n',
       'ashleyTalk-extra-before')]),

    # --- submission hooks ------------------------------------------------
    ("hallway",
     [('<<bigsishallway>>\\',
       '<<subxHookHall>>\n',
       'hallway-subhook')]),

    ("Your room",
     [('<<roomUI>>',
       '<<subxRoomExtra>>\n',
       'yourroom-extra')]),

    ("Livingroom",
     [('<<claraLivingroom>>',
       '<<subxCouchHook>>\n',
       'livingroom-subhook')]),

    ("Bar",
     [('<<bigsisbarIcon>> <<lilsisbarIcon>>',
       '<<subxBarExtra>>',
       'bar-extra')]),

    ("Outside",
     [('<<outsideImage>>',
       '<<subxStreetHook>>\n',
       'outside-subhook')]),

    # --- Liam: raise the sub path for a male MC --------------------------
    ("liam",
     [('[[Go back->gnhallway]]',
       '<<if $liamsub >= 40>>\n'
       '<<link "Liam has an offer for you">><<goto "subxLiamDare">><</link>>\n'
       '<</if>>\n',
       'liam-subhook')]),

    # --- Gang HQ: Tray tests the new blood ---------------------------------
    ("trayroom",
     [('<<tray>> What do you want?<</tray>>',
       '<<if not $subxKneelTray and $playerCorruption >= 15>>\n'
       '<<link "Tray wants to see what you are">><<goto "subxKneelToTray">><</link>>\n'
       '<</if>>\n',
       'trayroom-subhook')]),

    # --- Night raids / house capture --------------------------------------
    ("houseRaidCaught",
     [('<img src="img/ai/ganghqboss.png" style="max-width:80%;">',
       '<<set $eventLock to true>>\n'
       '<<link "They decide what you are for">><<goto "gnraidSub">><</link>>\n',
       'houseRaidCaught-subhook')]),
]


# anchored insertions that need a closing/opening brace pattern
def apply_hooks(src_by_name):
    """Returns {passage: new_text} for passages that got a hook."""
    out = {}
    for name, items in HOOKS:
        text = src_by_name.get(name)
        if text is None:
            print("  !! hook target missing:", name)
            continue
        if MARK in text:
            continue                      # already patched, stay idempotent
        new = text
        for anchor, insert, mid in items:
            if insert == "":
                continue
            if new.count(anchor) != 1:
                print("  !! anchor not unique in %s: %r (%d)" % (name, anchor, new.count(anchor)))
                continue
            if mid.endswith("-before"):
                new = new.replace(anchor, insert + anchor, 1)
            else:
                new = new.replace(anchor, anchor + "\n" + insert, 1)
        if new != text:
            new = new + "\n" + MARK          # marker at the very end
            out[name] = new
    return out


# --------------------------------------------------------------------------
# extra scenes reached from the wave-2 hooks
# --------------------------------------------------------------------------
P("subxBathGrab", r"""
The door clicks shut behind you and doesn't open again. Two of them are in here, and neither of them pretends to be waiting for the toilet.
<<gangmember>> Locked. So nobody walks in on us being polite to each other.<</gangmember>>
<<player>> What do you want?<</player>>
<<gangmember>> Guess.<</gangmember>>
He pushes you back against the sink and holds you there with a hand on your chest, and the cold tile bites into your back.
<video src="img/angel/bathroomgang.webm" autoplay muted loop style="max-width:60%;"></video>
<<if $ts>>
<<gangmember>> Look at her. Still trying to look like she's got a say in this.<</gangmember>>
<<else>>
<<gangmember>> You can keep the tough face on. It's not going to change what happens in the next ten minutes.<</gangmember>>
<</if>>
[[Let them do what they want->subxBathGive]]
[[Push past them->subxBathRefuse]]
""")

P("subxBathGive", r"""
<<silently>>
<<set $playerCorruption += 9>>
<<set $gangdom += 3>>
<<set $subxTaken += 1>>
<<set $energy -= 20>>
<<advanceHour>>
<</silently>>
You stop resisting, and the room gets quieter, and that's somehow worse than the struggle would have been.
<video src="img/angel/bathroomgang.webm" autoplay muted loop style="max-width:60%;"></video>
<<if $playerCorruption >= 60>>
<<gangmember>> There it is. You've stopped pretending you hate this.<</gangmember>>
<<player>> ...Shut up.<</player>>
<<gangmember>> Make me.<</gangmember>>
You don't.
<<else>>
You keep your eyes on the ceiling tiles and count them until he's finished with you.
<</if>>
<img src="img/angel/showercaught.jpg" alt="" style="max-width:55%;">
<<gangmember>> Clean yourself up. You look used.<</gangmember>>
<em>Player corruption increased.</em>
[[Get out->hallway]]
""")

P("subxBathRefuse", r"""
<<player>> Get out of my way.<</player>>
<<if $playerStrength >= 50>>
You drive an elbow into his ribs, shove the other one into the door and get it open before either of them recovers. One of them shouts after you, and it isn't a threat, it's a promise.
<em>You got out. Gang dom decreased.</em>
<<silently>>
<<set $playerStrength += 3>>
<<set $gangdom -= 4>>
<<set $energy -= 15>>
<<set $subxRefused += 1>>
<</silently>>
[[Keep walking->hallway]]
<<else>>
He slams you back against the tile and the room spins for a second.
<img src="img/angel/beaten1.webm" alt="" style="max-width:55%;">
<<gangmember>> Wrong answer. Now you get it the hard way.<</gangmember>>
<video src="img/angel/bathroomgang.webm" autoplay muted loop style="max-width:60%;"></video>
<em>Player corruption increased greatly. You lost strength.</em>
<<silently>>
<<set $playerStrength -= 4>>
<<set $playerCorruption += 10>>
<<set $gangdom += 4>>
<<set $energy -= 30>>
<</silently>>
[[Get up when you can->hallway]]
<</if>>
""")

P("subxKitchenUse", r"""
You come in for water and stop in the doorway, because the kitchen isn't empty and the conversation dies the moment they see you.
<<gangmember>> Perfect. We were just talking about who has to go out in the dark, and then you walked in looking like a solution.<</gangmember>>
<<player>> I'm not doing your rounds.<</player>>
<<gangmember>> No. You're doing something better for morale.<</gangmember>>
He hooks a foot around a chair leg and pulls it out, and pats the seat like a man calling a dog.
<video src="img/others/gang/ts/tsoutsideevent1.gif" alt="" style="max-width:55%;"></video>
<<link "Sit down and be useful">>
<<goto "subxKitchenGive">>
<</link>>
<<link "Walk back out">>
<<goto "subxKitchenRefuse">>
<</link>>
""")

P("subxKitchenGive", r"""
<<silently>>
<<set $playerCorruption += 8>>
<<set $gangdom += 3>>
<<set $subxTaken += 1>>
<<set $energy -= 20>>
<<advanceHour>>
<</silently>>
You sit. He stands behind the chair and puts a hand on your shoulder like a boss about to give a performance review, and the others laugh at something that isn't a joke.
<video src="img/others/gang/ts/tsoutsideevent1.gif" alt="" style="max-width:55%;"></video>
<video src="img/others/gang/ts/suck3.webp" alt="" style="max-width:0%;"></video>
<<gangmember>> Everyone gets a turn before the night shift. That's fair, isn't it.<</gangmember>>
<<if $playerCorruption >= 60>>
Fair. You agree out loud, and it isn't even a lie anymore, and none of them look surprised.
<<else>>
You don't answer. He takes the answer anyway.
<</if>>
<img src="img/others/gang/ts/cum1.webp" alt="" style="max-width:55%;">
<<gangmember>> Clean the counter on your way out. You made a mess.<</gangmember>>
<em>Player corruption increased. Gang dom increased.</em>
[[Get dressed and leave->hallway]]
""")

P("subxKitchenRefuse", r"""
<<player>> Get someone else. I'm not your morale.<</player>>
You turn around and walk back out before he can decide whether to be angry about it.
<<gangmember>> Hey! HEY!<</gangmember>>
Nobody follows you. That's how you know the house is still deciding what you are.
<em>You kept your terms.</em>
<<silently>>
<<set $subxRefused += 1>>
<<set $gangdom -= 2>>
<</silently>>
[[Back to the hallway->hallway]]
""")


HOOKS += [
    ("Bathroom",
     [('Go to [[hallway]]',
       '<<if $chaos and $gangdom >= 35 and random(1,100) > 80>>@@LINKBATH@@<</if>>\n',
       'bathroom-subhook')]),

    ("Kitchen",
     [('Go to [[hallway]]',
       '<<if $chaos and $gangdom >= 45 and $period isnot "Night" and random(1,100) > 78>>@@LINKKIT@@<</if>>\n',
       'kitchen-subhook')]),
]


HOOKS = [(n, [(a, i.replace("@@LINKBATH@@", '<<link "Someone follows you in">><<goto "subxBathGrab">><</link>>')
              .replace("@@LINKKIT@@", '<<link "They want you in the kitchen">><<goto "subxKitchenUse">><</link>>'), m)
          for a, i, m in items]) for n, items in HOOKS]


# ==========================================================================
# 3. INSTALLER
# ==========================================================================
STORYINIT_ADD = """
<!-- submission expansion state -->
<<set $subxVisits = 0>>
<<set $subxTaken = 0>>
<<set $subxOutfits = 0>>
<<set $subxRefused = 0>>
<<set $protectionWeek = 0>>
<<set $subxLastVisitorDay = 0>>
<<set $subxLastNightEvent = 0>>
<<set $subxCouchEvent = false>>
<<set $subxTouchGirls = 0>>
<<set $subxCouchWatched = 0>>
<<set $subxCouchUsed = false>>
<<set $subxDoorTaken = false>>
<<set $subxOutfitOffered = false>>
<<set $subxKneelTray = false>>
<<set $subxCassandraKneel = false>>
<<set $subxMomPunish = false>>
<<set $subxBigsisKneel = false>>
<<set $subxLiamDareDone = false>>
<<set $subxGroupMark = false>>
"""


def patch_storyinit(text):
    if "$subxVisits" in text:
        return text
    return text.rstrip("\n") + "\n" + STORYINIT_ADD



CHANGELOG_ADD = """
v0.6.1 - Fan addition: Submission & Talk expansion
-New: the MC can now be the passive one in gang scenes, with or without the pink pill
-New: 26 submissive passages (door visits, hallway grabs, wagers, couch, Tray's test, Liam's dare)
-New: room menu "Look at what you've become" with a submission track (outfits, counters)
-New: night visit event, hallway grab event, street wager event, house raid scene
-New: much deeper talk dialogue for Lily, Kendra, Ava, Aria, Nicole, Clara, Cassandra and Ashley
-New: "talk about what she really thinks" scenes for the sisters and Ava, "kneel" scenes for Kendra and Cassandra
-New: extra bar scene with a gang member who offers a deal
-New: gang Tray scene in his office (respects refusal, remembers submission)
-All media paths are the ones already shipped with the game (no new files required)
"""


def patch_changelog(text):
    if "Fan addition: Submission & Talk expansion" in text:
        return text
    if MARK in text:
        return text
    lines = text.split("\n")
    return lines[0] + "\n" + CHANGELOG_ADD + "\n".join(lines[1:])

def patch_passageheader(text):
    if "<<subxHook>>" in text:
        return text
    return text.rstrip("\n") + "\n<<subxHook>>\n" + MARK


def main(path):
    src = open(path, encoding="utf-8").read()
    i = src.find("<tw-storydata")
    head, body = src[:i], src[i:]

    # --- collect existing passages -------------------------------------
    pat = re.compile(r'<tw-passagedata([^>]*)>(.*?)</tw-passagedata>', re.S)
    entries = []
    by_name = {}
    max_pid = 0
    for m in pat.finditer(body):
        attrs, content = m.group(1), m.group(2)
        name = re.search(r'name="([^"]*)"', attrs).group(1)
        pid = int(re.search(r'pid="(\d+)"', attrs).group(1))
        max_pid = max(max_pid, pid)
        entries.append([attrs, content, name, pid])
        by_name[name] = content

    # --- modify existing passages --------------------------------------
    touched = {}
    for name, text in by_name.items():
        dec_text = dec(text)
        if name == "StoryInit":
            newdec = patch_storyinit(dec_text)
        elif name == "PassageHeader":
            newdec = patch_passageheader(dec_text)
        elif name == "Changelog (spoilers!)":
            newdec = patch_changelog(dec_text)
        else:
            newdec = None
        if newdec is not None and newdec != dec_text:
            touched[name] = newdec
    touched.update(apply_hooks({k: dec(v) for k, v in by_name.items()}))

    for e in entries:
        if e[2] in touched:
            e[1] = enc(touched[e[2]])

    # --- add new passages ----------------------------------------------
    added = 0
    for name, text in PASSAGES.items():
        if name in by_name:
            print("  !! skipping existing passage:", name)
            continue
        text = normalize_media(text)
        max_pid += 1
        attrs = (' pid="%d" name="%s" tags="" position="%d,%d" size="100,100"'
                 % (max_pid, name, 4000 + (max_pid % 20) * 20, 4000 + (max_pid // 20) * 20))
        entries.append([attrs, enc(text), name, max_pid])
        added += 1

    # --- rebuild --------------------------------------------------------
    # keep the original ordering for old passages, append new ones in order
    order = {e[2]: idx for idx, e in enumerate(entries)}
    blocks = []
    seen = set()
    for m in pat.finditer(body):
        pass
    # walk body sequentially, replacing in place, then append the new block
    out = []
    pos = 0
    newqueue = [e for e in entries if e[2] in PASSAGES and e[2] not in by_name]
    for m in pat.finditer(body):
        out.append(body[pos:m.start()])
        attrs, content, name, pid = m.group(1), m.group(2), re.search(r'name="([^"]*)"', m.group(1)).group(1), None
        content2 = touched.get(name, content)
        out.append("<tw-passagedata%s>%s</tw-passagedata>" % (attrs, content2))
        pos = m.end()
    out.append(body[pos:])
    body_new = "".join(out)

    extra = "".join("<tw-passagedata%s>%s</tw-passagedata>" % (e[0], e[1]) for e in newqueue)
    idx = body_new.rfind("</tw-storydata>")
    body_new = body_new[:idx] + extra + body_new[idx:]

    open(path, "w", encoding="utf-8").write(head + body_new)
    print("patched passages:", len(touched), "| added passages:", added)


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "City of Cinders.html"
    main(target)

