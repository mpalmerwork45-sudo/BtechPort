"""Act I after the first wage. Each job records its own outcome and return."""

from winter_maps import at, key

JENNER = "chi-expanded:jenner-jr7-d"
PHOENIX = "chi-expanded:phoenix-hawk-pxh-1"
HAWK = "chi-expanded:shadow-hawk-shd-2h"
THUNDERBOLT = "chi-expanded:thunderbolt-tdr-5s"
MARAUDER = "chi-expanded:marauder-mad-3r"
ROSTER = (HAWK, JENNER, PHOENIX, THUNDERBOLT, MARAUDER)

SCENES = {
    "practical": "Mara's college bench",
    "clock-supper": "The clock at the Split Pin",
    "freight-room": "The freight tavern",
    "water-works": "The Pipe End works",
    "medic": "Iona's field instruments",
    "broker": "The freight broker",
    "observation": "The guns above Dry Creek",
    "sinking-scout": "The cab and its equipment sled",
    "range-bay": "Limekiln's practice loan",
}

NOTES = {
    "college": "Repeat the local bearings. All three jobs open after the first wage.",
    "scout-choice": "One line from the wet side. Live pilot and equipment are separate persistent facts.",
    "scout-high": "Second approach, via the chalk road. A working tractor can save both.",
    "last-receipt": "Kade's retainer closes this ticket even after a failed attempt.",
    "rim-switchback": "The freight crew follows the longer grade. Record the followed road before paying.",
    "range-office": "Qualification is a ticket, a practical or Teo's tractor reference. Showing up for the drill counts toward supper.",
    "range-drill": "Uses a fresh tactical loan. Parked crew and property are outside this exercise.",
    "crew-medic": "Recruit Iona separately from wound care and reusable medical rolls.",
    "survey-reading": "Chart an old bore away from the main road. The Mapper speeds discovery.",
    "supper-ready": "The handoff to the north-gate chapter is available only after local work. No elapsed-time trigger.",
}


class Events:
    """Keep IDs and branches editable while sharing the small transaction forms."""

    def __init__(self, adventure):
        self.data = adventure

    def add(self, name, operation, **data):
        self.data["events"].append(dict(id=key(name), op=operation, **data))

    def say(self, name, text, to="end", art=None):
        self.add(name, "say", text=text, next=key(to), **self.portrait(art))

    def menu(self, name, text, *options, art=None, cancel="end"):
        self.add(name, "choice", text=text, cancel=key(cancel), options=[
            dict(label=label, next=key(target)) for label, target in options
        ], **self.portrait(art))

    @staticmethod
    def portrait(art):
        return dict(image=key(art)) if art else dict(portrait="none")

    def act(self, name, operation, to, fail="busy", **data):
        self.add(name, operation, next=key(to), failure=key(fail), **data)

    def check(self, name, yes, no, *conditions, match="all"):
        self.add(name, "check", match=match, conditions=list(conditions),
                 then=key(yes), **{"else": key(no)})

    def value(self, name, variable, value, to, action="set", once=0):
        self.act(name, "variable", to, variable=key(variable), value=value, action=action, once=once)

    def mark(self, name, to, item=None):
        self.value(name, item or name, 1, to)

    def objective(self, name, objective, state, to):
        self.act(name, "objective", to, objective=key(objective), state=state)

    def deal(self, name, contract, action, to, fail="busy"):
        self.act(name, "contract", to, fail, contract=key(contract), action=action, unchanged=key(to))

    def payment(self, name, to, *, cost=0, pay=0, fail="short-purse"):
        self.act(name, "payment", to, fail, cost=cost, pay=pay)

    def patch(self, name, to):
        self.act(name, "terrain", to, change=key(name), value=1)

    def transfer(self, name, location, point, to):
        self.act(name, "transfer", to, map=key(location), at=at(point))

    def revise(self, name, **fields):
        event = next(e for e in self.data["events"] if e["id"] == key(name))
        event.update(fields)
        return event


def condition(kind, target, value, compare="eq"):
    fields = dict(kind=kind, value=value, compare=compare)
    if target:
        fields["id"] = target if kind in ("has_kit", "party_skill") or ":" in target else key(target)
    return fields


def facts(**items):
    return [condition("variable", name.replace("_", "-"), value) for name, value in items.items()]


def college_and_tractor(e):
    e.check("college-door", "college", "clock", *facts(paid=1))
    e.menu("college", 'Mara braces a valve in a vice with her good hand. "Have a look at the board. The men with the clean overalls get all the easy jobs."',
           ("Read the work board", "job-board"), ("Help at the bench", "practical-check"),
           ("Ask Mara to join", "mara-already"), ("Ask about the college", "college-story"), ("Leave", "end"), art="practical")
    e.say("college-story", '"Vidal paid to build it. Before that we learnt by breaking somebody else\'s tools." Mara tightens the vice. "Now I only break the college\'s."', "college", "practical")
    e.menu("job-board", "The board has salt in its corners. Kade needs a scout brought off the flats. Teo wants a replacement gun barrel. Saturday's range list is on the back.",
           ("Last Light", "last-board"), ("Limekiln barrel", "barrel-board"),
           ("Saturday list", "range-bearings"), ("Where people eat", "pub-bearings"),
           ("Back to the bench", "college"), art="practical", cancel="college")
    e.say("last-board", "Kade has a table at the freight tavern. Go south past Shed 02. At the two tanks turn east along the pipe road. The tavern is the first door in the row of three.", "job-board")
    e.say("barrel-board", "Ask Bryan for the barrel at Recovery, Shed 01. Limekiln lies east of the salt camp. At the chalk crates take the wider road down and around the ridge.", "job-board")
    e.say("range-bearings", "Limekiln is east from the salt camp. Follow the chalk markers. The striped range hut is east of the observation post. Teo accepts a college stamp, his tractor reference or a paid ticket.", "job-board", "range-bay")
    e.say("pub-bearings", '"The night mess is at Four. Vondra eats at the Split Pin. From the road by the paired tanks, turn south down the lane opposite the infirmary turning. Look for the brass sign on the western pub."',
          "job-board", "clock-supper")
    e.check("practical-check", "practical-done", "practical-start", *facts(practical=1))
    e.menu("practical-start", '"Mara, right hand," says the examiner. Mara shows him the brace. You take her place. The hose swells against a shut valve. The gauge is still rising.',
           ("Bleed the line first", "practical-pass"),
           ("Undo the coupling", "practical-miss"), ("Give Mara the bench", "college"),
           art="practical", cancel="college")
    e.say("practical-miss", 'Mara catches your spanner. "Look at the gauge. Everything on this side is still under pressure." She sets the stop and gives you another try.', "practical-start", "practical")
    e.mark("practical-pass", "practical-paid", "practical")
    e.act("practical-paid", "reward", "practical-stamp", credits=48)
    e.say("practical-stamp", 'The needle drops before you loosen the coupling. The examiner stamps your range card. Mara splits her Saturday pay with you. Your share is 48 C-bills.', "college", "practical")
    e.say("practical-done", 'Mara holds up the card. "Still stamped. We only have to pass it once."', "college", "practical")
    e.check("mara-already", "mara-hired", "hire-mara-terms", condition("recruited", "mara-crew", 1))
    e.menu("hire-mara-terms", '"I can rig a winch or splice a cooling line. Thirty C-bills covers my lost shift. But I want to see some of the country between the sheds."',
           ("Hire Mara for 30", "mara-yard"), ("Later", "college"), art="practical", cancel="college")
    e.transfer("mara-yard","dry-creek",(19,46),"hire-mara")
    e.act("hire-mara", "recruit", "mara-hired", "hire-full", cost=30, person=key("mara-crew"))
    e.say("mara-hired", 'Mara leaves the vice open for the next apprentice. "Keep the spanner. I\'ve got a better one."', "college", "practical")
    e.say("hire-full", '"Come back with a place on the crew and enough to cover the shift."')

    e.check("tractor-desk", "tractor-check", "tractor-early", *facts(paid=1))
    e.say("tractor-early", 'A note is clipped to the stalled tractor. "Teo Costa, Shed 04 after shift."', art="teo")
    e.check("tractor-check", "tractor-running", "tractor-bench", *facts(tractor_ready=1))
    e.menu("tractor-bench", 'Teo wipes a finger across the glass bowl. "Fires for one turn, then dies under load. Get it running and I\'ll vouch for you at the range. The winch runs off the same motor."',
           ("Examine the fuel feed", "tractor-feed"), ("Ask a fitter", "tractor-fitter"),
           ("Leave it for now", "end"), art="teo")
    e.menu("tractor-feed", "The bowl fills with bubbles when Teo cranks. There's a wet ring under the loose feed union. Beside it is a fresh, clean ignition lead.",
           ("Seat the feed union", "tractor-ready-apron"), ("Replace the lead", "tractor-wrong"),
           ("Stand back", "tractor-bench"), art="teo", cancel="tractor-bench")
    e.say("tractor-wrong", "The new lead sparks as well as the old one. Teo points at another bubble in the bowl.", "tractor-feed", "teo")
    e.check("tractor-fitter", "tractor-shortcut", "tractor-fitter-tell", condition("party_skill", "tech", 4, "ge"))
    e.say("tractor-shortcut", '"Someone left that union finger-tight." Mara seats it with the small spanner. Teo gives the starter another turn.', "tractor-ready-apron", "practical")
    e.say("tractor-fitter-tell", '"Mara works at the college in Shed Three. She\'ll save you the guesswork. Or take a look at the fuel bowl yourself."', "tractor-bench", "teo")
    e.transfer("tractor-ready-apron","dry-creek",(24,56),"tractor-mend")
    e.patch("tractor-mend", "tractor-signed")
    e.mark("tractor-signed", "tractor-running", "tractor-ready")
    e.say("tractor-running", 'The motor runs without a cough. Teo lets the winch pull his stool halfway to the door. "Take it if somebody needs a lift. I put your name on the Saturday list."', art="teo")


def salt_rescue(e):
    e.check("freight-room", "freight-menu", "freight-early", *facts(paid=1))
    e.menu("freight-early", 'The haulier turns a weathered plate over on the bar. "You\'re out early. Get a yard wage under your belt and I may have a lead."',
           ("Ask about the road", "freight-directions"), ("Leave", "end"), art="freight-room")
    e.menu("freight-menu", 'The freight tavern faces the tracks. Its windows shake with each car. A haulier has set aside a brass key and a scuffed freight chit.',
           ("Captain Kade", "last-state"), ("Ask about the road", "freight-directions"),
           ("Talk to the driver", "sima-route"), ("Leave", "end"), art="freight-room")
    e.say("freight-directions", '"Up through the north gate to the salt camp. At the camp road turn east under the chalk marker. Turn north at the white post for the wet track or at the fork farther east for firm ground."')
    e.check("last-state", "last-receipt", "last-active", condition("contract", "last-light", "paid"))
    e.check("last-active", "last-pending", "last-offer", condition("contract", "last-light", "active"))
    e.check("last-pending", "last-resolve", "last-directions", condition("variable", "scout-result", 0, "ne"))
    e.menu("last-offer", 'Kade folds the chit. "My scout Sima dragged her kit into a salt pan. A 125 C-bill retainer, less four per cent, for a report. More if you bring her or the sled. Her cab is listing."',
           ("Take the rescue", "last-start"), ("Ask for bearings", "last-where"), ("Later", "freight-menu"),
           art="freight-room", cancel="freight-menu")
    e.say("last-where", '"North to the salt camp, east along the new road. First chalk post is the low track. Take the farther turning north if you want solid ground."', "last-offer", "freight-room")
    e.deal("last-start", "last-light", "accept", "last-directions")
    e.say("last-directions", 'Kade hands you a radio crystal. "There are two lines. Cut one and the other will hold awhile. Teo has a winch if you can get it running. Find the chalk posts on the road east from the salt camp."',
          art="freight-room")
    for suffix, approach in (("arrival", "scout-choice"), ("high-arrival", "scout-high")):
        e.check("scout-"+suffix, "scout-"+suffix+"-unsettled", "scout-quiet", *facts(scout_result=0))
        e.check("scout-"+suffix+"-unsettled", approach, "scout-look",
                condition("contract", "last-light", "active"))
    e.say("scout-look", "The salt here has fresh tyre marks. A note nailed to a post gives Kade's address, the tavern by the freight tracks.")
    e.say("scout-quiet", "The sunk tyre left a black tooth in the salt. Its outline will outlast the next rain.", art="sinking-scout")
    e.menu("scout-choice", 'The cab leans toward the sled. "My door still opens," the scout calls. The cable tightens. One line will carry weight. You can still reach the solid bank around the eastern fork.',
           ("Cut the sled free", "rescue-person"), ("Pull out the sled", "rescue-equipment"),
           ("Try both by hand", "salting"), ("Walk the firm bank", "end"), art="sinking-scout")
    e.menu("salting", 'Both lines tighten. The cab goes down to its window. "Only the door now," the radio says. Haul both again and they will drag each other under.',
           ("Cut the sled free", "rescue-person"), ("Pull out the sled", "rescue-equipment"),
           ("Keep pulling both", "rescue-failed"), ("Let the lines down", "scout-choice"),
           art="sinking-scout", cancel="scout-choice")
    e.menu("scout-high", "On the chalk lip there is room to swing a winch. The driver knocks twice on the cab. It settles another inch. Teo could put two lines out from here.",
           ("Use Teo's tractor", "rescue-winch"), ("Pull the driver out", "rescue-person"),
           ("Bring up the sled", "rescue-equipment"), ("Leave for now", "end"), art="sinking-scout")
    e.check("rescue-winch", "raised-scout", "silent-winch", *facts(tractor_ready=1))
    e.say("silent-winch", "Teo's tractor is still out of service. Bring it from the bay west of the back lane at Shed 02, or use one line now.", "scout-high", "sinking-scout")
    e.patch("raised-scout", "raised-skid")
    e.patch("raised-skid", "rescue-both")
    for name,result,caption in (
        ("rescue-person",1,'The driver rolls onto the chalk and cradles her ribs. The orange skid goes under. "Tell Kade I had both hands on the wheel."'),
        ("rescue-equipment",2,"The skid comes clear. A boot dents the cab door from inside. Then the wind wipes the last exposed corner of its roof."),
        ("rescue-both",3,'The tractor rocks back on its tracks. The two lines hold. The driver comes over the lip first. Teo puts one foot on the orange skid. "I\'ll invoice you for the boot prints."'),
        ("rescue-failed",4,"You back away under a rippling sheet of salt. The radio gives one sharp click. The cab is too far down for another lift."),
    ):
        follow = name+"-result"
        if result!=3:
            e.act(name+"-pan", "terrain", follow, change=key("raised-scout"), value=1)
            e.act(name+"-skid", "terrain", name+"-pan", change=key("raised-skid"), value=1)
            follow = name+"-skid"
        e.value(name, "scout-result", result, follow)
        e.say(name+"-result", caption, "last-return", "sinking-scout")
    e.say("last-return", "Take your report back to Kade at the freight tavern. Follow the chalk markers west to the salt camp, then take the south lane out of town.")
    e.revise("scout-quiet", portrait="none").pop("image", None)
    e.check("last-resolve", "last-file", "last-directions", condition("variable", "scout-result", 0, "gt"))
    e.objective("last-file", "last-light-job", "complete", "last-pay")
    e.deal("last-pay", "last-light", "settle", "last-fee")
    e.check("last-fee", "last-both-bonus", "last-one", *facts(scout_result=3))
    e.check("last-one", "last-person-bonus", "last-sled-check", *facts(scout_result=1))
    e.check("last-sled-check", "last-sled-bonus", "last-receipt", *facts(scout_result=2))
    for name,credits in (("both",144),("person",96),("sled",48)):
        e.act("last-"+name+"-bonus", "reward", "last-receipt", credits=credits)
    e.check("last-receipt", "last-both-slip", "last-one-slip", *facts(scout_result=3))
    e.check("last-one-slip", "last-person-slip", "last-sled-slip-check", *facts(scout_result=1))
    e.check("last-sled-slip-check", "last-sled-slip", "last-empty-slip", *facts(scout_result=2))
    for name, text in (
        ("both", '"The girl and the gear." Kade turns the chit over. "A 125 retainer, four per cent off. A further 144 in your hand. I keep my end."'),
        ("person", '"Sima\'s at the other end of the bar." Kade signs a 125 retainer. "Four per cent off, plus 96 for bringing her back. I\'ll find another skid."'),
        ("sled", 'Kade takes the key to the skid. "The retainer is 125, less four per cent. Another 48 for the gear." She leaves the other key on the table.'),
        ("empty", 'Kade folds the chit small enough to fit in an empty glass. "The retainer was for going. A hundred and twenty in your hand. Tell me where she went under."'),
    ):
        e.say("last-"+name+"-slip", text, "freight-menu", "freight-room")
    e.check("sima-route", "sima-hired", "sima-available", condition("recruited", "sima", 1))
    e.check("sima-available", "sima-offer", "sima-away", *facts(scout_result=1), *facts(scout_result=3), match="any")
    e.check("sima-away", "sima-running", "sima-empty", *facts(scout_result=0))
    e.say("sima-running", '"Sima\'s out on a run." The haulier curls two fingers round the spare key on the bar.', "freight-menu", "freight-room")
    e.say("sima-empty", "Her chair is pushed in. Both keys are lying on the bar, beside one empty glass.", "freight-menu", "freight-room")
    e.menu("sima-offer", 'Sima eases a hand off her ribs. "I can drive. Put twenty-five on the bar for the room and I\'ll take your second seat. Treat these ribs before we have to run."',
           ("Hire Sima for 25", "sima-yard"), ("Give her time", "freight-menu"), art="freight-room", cancel="freight-menu")
    e.transfer("sima-yard","freight-yard",(7,9),"hire-sima")
    e.act("hire-sima", "recruit", "sima-hired", "hire-full", cost=25, person=key("sima"))
    e.say("sima-hired", 'Sima walks to the door without picking up the key. "Let her keep it."', "freight-menu", "freight-room")


def limekiln(e):
    def bolt(name, yes, no, status):
        e.check(name, yes, no, condition("contract", "barrel-run", status))

    e.menu("recovery-work", 'Bryan wipes chalk off a long weight ticket. "I\'ve got Teo\'s replacement barrel. It belongs at Limekiln. There\'s also always a yard tally to do."',
           ("Ask for the barrel", "barrel-state"), ("Tally stock for 50", "tally-terms"),
           ("Check the freight bay", "repair-bearings"), ("Ask about the test", "teo"),
           ("Back to the office", "office"), art="bryan", cancel="office")
    bolt("barrel-state", "barrel-copy", "barrel-active", "paid")
    bolt("barrel-active", "barrel-directions", "barrel-terms", "active")
    e.say("barrel-copy", 'Bryan checks Teo\'s weight slip. "Signed at Limekiln. A clean 336 after the levy." He sets it back on the clip.', "recovery-work", "bryan")
    e.menu("barrel-terms", '"Three hundred and fifty gross. Guide the freight crew to the gun shed. Keep the barrel in its cradle. East at the salt camp. The wider switchback goes south at the double crates."',
           ("Guide the load", "barrel-sign"), ("Another time", "recovery-work"), art="bryan", cancel="recovery-work")
    e.deal("barrel-sign", "barrel-run", "accept", "barrel-directions")
    e.say("barrel-directions", 'Bryan marks the ticket with a short blue line. "The crew will follow your lead. Watch the chalk marks east of the salt camp. If in doubt, take the south switchback."',
          art="bryan")
    bolt("rim-switchback", "switchback-check", "end", "active")
    e.check("switchback-check", "end", "switchback-wait", condition("variable", "barrel-route", 0, "ne"))
    e.act("switchback-wait", "wait", "switchback-grade", minutes=12)
    e.value("switchback-grade", "barrel-route", 1, "switchback")
    e.say("switchback", 'The driver takes the wide bend and eases the cradle round on its chocks. You wait for him to catch up. "Long way, dry bearings." Follow the chalk road up to the sheds.')
    bolt("rim-short", "cut-check", "end", "active")
    e.check("cut-check", "end", "cut-offer", condition("variable", "barrel-route", 0, "ne"))
    e.menu("cut-offer", 'The road pitches sharply above you. The driver looks at the cradle. "I can try this cut if the winch is working or a fitter can chock the wheels. It\'s a drop if we slip."',
           ("Rig a safe pull", "cut-capable"), ("Go round the ridge", "end"), art="teo")
    e.check("cut-capable", "cut-wait", "cut-blocked", *facts(tractor_ready=1),
            condition("party_skill", "tech", 4, "ge"), match="any")
    e.say("cut-blocked", "The driver leaves the brake on. Follow the wider road south around the ridge. There is room for the load there.")
    e.act("cut-wait", "wait", "cut-grade", minutes=5)
    e.value("cut-grade", "barrel-route", 2, "cut-crossing")
    e.say("cut-crossing", 'The chocks come away one at a time. The barrel stays level until the wheels reach chalk. "That saved the crew a walk."')
    bolt("barrel-desk", "barrel-delivery", "barrel-return-check", "active")
    bolt("barrel-return-check", "kiln-quiet", "barrel-awaiting", "paid")
    e.say("barrel-awaiting", 'Teo is scraping an empty cradle. "Ask Bryan about my barrel at Recovery. He has the weight ticket."', art="teo")
    e.check("barrel-delivery", "barrel-complete", "barrel-no-grade", condition("variable", "barrel-route", 0, "ne"))
    e.say("barrel-no-grade", '"Where is the load?" Teo sets down his file. "Take either graded road below the ridge. We can\'t get it up over this bank."', art="teo")
    e.objective("barrel-complete", "barrel-job", "complete", "barrel-pay")
    e.deal("barrel-pay", "barrel-run", "settle", "barrel-receipt")
    e.say("barrel-receipt", 'The hook comes taut. Teo puts a hand on the cradle until it stops moving. "Three hundred fifty gross. Fourteen for repatriation. Three hundred thirty-six for the long end of a barrel."',
          "kiln-quiet", "teo")
    e.menu("kiln-quiet", 'Teo oils the threads. "The guns are all up here. Down at Dry Creek you just hear the cups."',
           ("Find the scope", "look-bearings"), ("Ask about Saturday", "range-near"), ("Leave", "end"), art="teo")
    e.say("look-bearings", '"East along the apron. Look for the dish and the silver roof. Come and see what that ridge does to the sight line."')
    e.say("range-near", '"Keep going east past the scope. Three jacks and a striped sill. That\'s where the Saturday machines are."')
    e.menu("observation", "You can see the two fuel tanks through the notch. Then the silver roof of Three. A line chalked on the glass runs over the far edge of the apprentices' roof.",
           ("Find Shed Three", "mark-yard-bearing"), ("Ask about the ridge", "ridge-explain"), ("Go outside", "end"), art="observation")
    e.mark("mark-yard-bearing", "ridge-explain", "bearing")
    e.say("ridge-explain", '"From our end you can put the sight right on the apron. From your end all you see is chalk." Teo knocks dirt off the tripod. "Good country to lose anything in."',
          "observation", "observation")
    e.menu("tally-terms", '"Count the links on the rack. There\'s always another crate. Fifty gross, two off for repatriation. Take five minutes to check the numbers."',
           ("Count one crate", "tally-work"), ("Leave the tally", "recovery-work"), art="bryan", cancel="recovery-work")
    e.act("tally-work", "wait", "tally-pay", minutes=5)
    e.payment("tally-pay", "tally-slip", pay=48)
    e.say("tally-slip", 'The chain has every link. Bryan pencils in 50, then 2 beneath it. "Forty-eight for counting. Imagine what we\'d pay you for arithmetic."',
          "recovery-work", "bryan")


def range_work(e):
    e.check("range-office", "range-qualification", "range-early", *facts(paid=1))
    e.say("range-early", 'The range clerk looks at your fresh licence. "Bring me a settled job slip from Recovery. Then we can talk about a seat."', art="range-bay")
    e.check("range-qualification", "range-menu", "range-short", *facts(practical=1), *facts(tractor_ready=1),
            condition("contract", "ticket", "paid"), match="any")
    e.menu("range-short", 'The clerk holds up an empty card. "Teo will sign if you get his tractor going. A stamped practical from the college will do. Otherwise a hundred down buys the supervised seat."',
           ("Buy ticket for 100", "buy"), ("Go back to town", "end"), art="range-bay")
    e.menu("range-menu", "The marshal checks your card. The range supplies a Thunderbolt. Your people and machines stay in the waiting yard. The supervised pass is free. Call the marshal to withdraw.",
           ("Supervised pass", "drill-terms"), ("Bout with Teo", "teo-bout-terms"),
           ("Bout with Vondra", "vondra-bout-terms"), ("Read the rates", "range-rates"),
           ("Leave the range", "end"), art="range-bay")
    e.say("range-rates", "A bout is over when a machine falls or the marshal calls time after eight rounds. Teo's stake is 50, Vondra's 100. Win and the clerk pays 240 or 480 after levy. A loss or withdrawal costs your stake. The house pays for the loan's repairs.",
          "range-pub", "range-bay")
    e.say("range-pub", '"Find Vondra at the Split Pin after the firing stops. Down in Dry Creek take the south lane opposite the infirmary turning, by the paired tanks. The brass sign marks the pub."',
          "range-menu", "clock-supper")
    e.menu("drill-terms", 'Teo slaps the rail. "A light machine will try to run your edge. Watch who goes after it. Four rounds or a stopped machine. No stake."',
           ("Take the Thunderbolt", "range-drill"), ("Back to the board", "range-menu"), art="range-bay", cancel="range-menu")
    e.add("range-drill", "battle", encounter=key("drill"), win=key("drill-finish"),
          loss=key("drill-loss"), flee=key("drill-withdraw"), failure=key("range-abort"))
    e.say("drill-finish", 'The two long arms of Vondra\'s Marauder settle back to his sides. A novice had followed the target too far. Vondra took the line between them. The marshal initials your card.',
          "range-first-exit", "range-bay")
    e.say("drill-loss", '"That\'s a dead machine," the marshal says. "Stay in your seat. The line is cold." Teo waits with a sketch of the crossfire.', "range-first-exit", "teo")
    e.say("drill-withdraw", 'The marshal takes your call and initials the card. "You can always come back in. The good ones learn where the exit is."', "range-first-exit", "range-bay")
    e.check("range-first-exit", "range-seen", "range-first-pub",condition("objective","range-visit","complete"))
    e.say("range-first-pub", '"The Colonel will be at the Split Pin after shift. In Dry Creek go south where the lane turns north for the infirmary. Look for the brass sign. He\'ll want to know what you saw at the scope."',
          "range-seen", "clock-supper")
    e.objective("range-seen", "range-visit", "complete", "range-menu")
    e.say("range-abort", "The marshal holds the line until the bay clears. Come back for another start.", "range-menu", "range-bay")

    for contender, stake, prize, quotes in (
        ("teo",50,240,('Teo calls out from his ladder. "I\'ll take the close lane."',
                       '"I told you where I\'d come from," Teo says. "You made me regret it."',
                       'Teo draws the two tracks on the back of the slip. "See where you let me turn?"')),
        ("vondra",100,480,("Vondra walks around his Marauder. You hear him close the canopy.",
                           "Vondra checks both arm mounts. He takes off one glove and offers his hand.",
                           'Vondra takes a hand off the ladder. "I could see both arms from where you stood."')),
    ):
        stem = contender+"-bout"
        e.menu(stem+"-terms", f"{quotes[0]} Stake {stake} up front. Win and the clerk pays {prize} after levy. Call the marshal to concede.",
               ("Put down the stake", stem+"-stake"), ("Back to the board", "range-menu"),
               art="teo" if contender=="teo" else "range-bay", cancel="range-menu")
        e.payment(stem+"-stake", stem, cost=stake, fail="range-no-stake")
        e.add(stem, "battle", encounter=key("bout-"+contender), win=key(stem+"-prize"),
              loss=key(stem+"-loss"), flee=key(stem+"-loss"), failure=key(stem+"-refund"))
        e.payment(stem+"-refund", "range-abort", pay=stake)
        e.payment(stem+"-prize", stem+"-win", pay=prize)
        e.say(stem+"-win", f"{quotes[1]} The clerk counts {prize} C-bills into your palm.",
              "range-first-exit", "range-bay")
        e.say(stem+"-loss", f"The clerk keeps your {stake} C-bill stake. {quotes[2]}", "range-first-exit",
              "teo" if contender=="teo" else "range-bay")
    e.say("range-no-stake", 'The marshal slides the slip back. "You can always take the supervised pass."', "range-menu", "range-bay")
    e.say("drill-call", 'Teo\'s voice comes over the line. "Hold the turn. If you go looking for the light machine, leave yourself room to come back."')
    e.act("drill-cover", "reinforce", "drill-signal", "end", group=key("range-cover"), radius=3)
    e.say("drill-signal", '"Get off the line," comes a low voice. A novice\'s Hawk turns broadside. Vondra brings both arms up between it and the target. The light machine breaks its run.')
    for name,result in (("drill-whistle","win"),("bout-whistle","loss")):
        e.act(name, "battle_end", "end", "end", result=result)


def services(e):
    e.say("short-purse", '"There\'s a column for cash and a column for promises," the clerk says. "This one goes in cash."')
    e.revise("kit-counter", image=key("medic"))
    e.revise("kit-counter")["options"][-1:-1] = [
        dict(label="Talk to Iona", next=key("crew-medic")),
        dict(label="Treatment for 25", next=key("clinic-treatment")),
    ]
    e.check("crew-medic", "iona-hired", "iona-terms", condition("recruited", "iona", 1))
    e.menu("iona-terms", 'Iona shuts the clasp on her instrument roll. "I trained for field surgery. Forty-five covers my shift at the clinic. You supply the roll. I come with you."',
           ("Hire Iona for 45", "iona-yard"), ("Ask about injuries", "iona-advice"),
           ("Back to supplies", "kit-counter"), art="medic", cancel="kit-counter")
    e.say("iona-advice", '"Splint first. A fresh cut closes in the field if you have a steady hand and the instruments. If you don\'t, get the patient back to this cot."',
          "iona-terms", "medic")
    e.act("hire-iona", "recruit", "iona-hired", "hire-full", person=key("iona"), cost=45)
    e.transfer("iona-yard","dry-creek",(11,45),"hire-iona")
    e.say("iona-hired", '"Let me finish this roll." Iona folds the last clasp back into place. "I\'ll be by the door."', "kit-counter", "medic")
    e.act("clinic-treatment", "heal", "clinic-treated", "clinic-short", cost=25, unchanged=key("clinic-fine"))
    e.say("clinic-treated", "The nurse settles the whole crew before she settles the bill. Twenty-five C-bills and every bandage fresh.", "kit-counter", "medic")
    e.say("clinic-fine", '"I can\'t find a cut on any of you. Save it."', "kit-counter", "medic")
    e.say("clinic-short", '"It\'s 25 for the dressings. Take the cot a minute and see who can help."', "kit-counter", "medic")

    e.menu("broker-desk", 'The broker runs a thumbnail along a dent in the sale plate. "I keep a full yard. You need a free bay for a runner. A share in my stripped Jenner costs six hundred and fifty."',
           ("Browse the machines", "broker-stock"), ("Ask about the wreck", "wreck-state"),
           ("Read my account", "yard-account"), ("Leave", "end"), art="broker")
    e.transfer("broker-stock","freight-yard",(15,9),"broker-catalogue")
    e.add("broker-catalogue", "shop", shop=key("freight-stock"), next=key("broker-desk"))
    e.check("wreck-state", "wreck-sold", "wreck-terms", *facts(wreck_bought=1))
    e.menu("wreck-terms", '"Six hundred and fifty buys my share. Half armour, empty bins. It will walk. Buy it as it stands, or I sell it on to the next driver."',
           ("Buy the wreck for 650", "wreck-apron"), ("Leave it on the rack", "broker-desk"), art="broker", cancel="broker-desk")
    e.transfer("wreck-apron","freight-yard",(15,9),"wreck-buy")
    e.act("wreck-buy", "salvage", "wreck-tag", "wreck-refused", cost=650, mech=JENNER, unchanged=key("wreck-sold"))
    e.mark("wreck-tag", "wreck-receipt", "wreck-bought")
    e.say("wreck-receipt", 'The broker cuts the tie on its old papers. "Yours. The repair bay is next door to the east. Pay on the work, one bill at a time."', "broker-desk", "broker")
    e.say("wreck-sold", "The rack is empty. The broker has a copy of the old yellow plate under his glass.", "broker-desk", "broker")
    e.say("wreck-refused", '"I need the six hundred and fifty and a free bay. An old chassis still takes up a good deal of room."', "broker-desk", "broker")
    e.menu("yard-account", 'The broker squares the ledger. "Pay your outstanding yard debt in one sum when you can meet it. If you need a wage first, Bryan can always find a tally."',
           ("Settle the debt", "yard-clear"), ("Back", "broker-desk"), art="broker", cancel="broker-desk")
    e.act("yard-clear", "pay_debt", "yard-paid", "yard-short", amount=4294967295, unchanged=key("yard-even"))
    e.say("yard-paid", "The broker takes down the last marker. Your yard debt is cleared.", "broker-desk", "broker")
    e.say("yard-short", '"Come back when the cash covers the note."', "broker-desk", "broker")
    e.say("yard-even", '"Your column is clean."', "broker-desk", "broker")
    e.say("repair-bearings", '"South past Two. East at the paired tanks. Third door in the freight yard. Let the broker on the middle door tell you what it\'s worth first."', "recovery-work", "bryan")
    e.menu("repair-desk", 'A fitter rolls out from under a jack. "Sixty for the repair invoice. Thirty-five to fill the ammunition bins. The machines have to be here, in the apron."',
           ("Repair fleet for 60", "bay-repair"), ("Fill bins for 35", "bay-rearm"),
           ("Check the storage bays", "bay-storage"), ("Leave", "end"), art="bryan")
    for service,price,text in (("repair",60,"The fitter shows you the plates before the jacks come down."),
                               ("rearm",35,"A shot of white paint marks each full bin.")):
        e.act("bay-"+service, service, "bay-"+service+"-done", "bay-refused",
              cost=price, unchanged=key("bay-sound"))
        e.say("bay-"+service+"-done", text, "repair-desk", "bryan")
    e.say("bay-refused", "The fitter needs a serviceable machine and enough money to cover the bill.", "repair-desk", "bryan")
    e.say("bay-sound", '"Nothing to charge for, then."', "repair-desk", "bryan")
    e.add("bay-storage", "hangar", next=key("repair-desk"))
    e.revise("repair-desk")["options"].insert(-1,dict(label="Ask about clean paint",next=key("paint-state")))
    e.check("paint-state","paint-closed","paint-active",condition("contract","clean-paint","paid"))
    e.check("paint-active","paint-return","paint-terms",condition("contract","clean-paint","active"))
    e.check("paint-return","paint-pay","paint-plate",condition("objective","clean-paint-job","complete"))
    e.menu("paint-terms",'A yellow crest sits under the primer. "Do a stress check and strip the plate. Twenty-five gross. Test the cracked leg at low load. Full throw can draw a 900 C-bill charge for opening the weld."',
           ("Take the inspection","paint-apron"),("Leave the plate","repair-desk"),art="broker",cancel="repair-desk")
    e.transfer("paint-apron","freight-yard",(20,9),"paint-take")
    e.deal("paint-take","clean-paint","accept","paint-plate","paint-refused")
    e.say("paint-refused",'"The permit needs one free pilot and bay. Bring the Hawk back first if it is still out on Recovery\'s ticket."', "repair-desk")
    e.menu("paint-plate",'The tester has two stops. The shallow stop leaves the leg nearly straight. The other stop puts the whole load on its cracked seam. The crest is still legible.',
           ("Low load, copy crest","paint-copy"),("Low load, strip it","paint-plain"),
           ("Full load - risk 900","paint-break"),("Put the tester down","repair-desk"),art="broker",cancel="repair-desk")
    e.mark("paint-copy","paint-file","freight-crest")
    e.say("paint-plain","The leg holds at the shallow stop. The yellow crest peels off in one piece. You drop it into the solvent tin.", "paint-file","broker")
    e.act("paint-break","loan_strain","paint-crack",contract=key("clean-paint"),points=3)
    e.say("paint-crack","The seam shines silver. The tester goes still. You have the promised inspection and a plate the shop will have to replace.","paint-file","broker")
    e.objective("paint-file","clean-paint-job","complete","paint-pay")
    e.deal("paint-pay","clean-paint","settle","paint-closed","paint-return-wait")
    e.say("paint-return-wait","Clear a little space in the apron and have the fitter close the ticket from the bay again.")
    e.check("paint-closed","paint-billed","paint-fine",condition("loan_charge","clean-paint",0,"gt"))
    e.say("paint-billed",'The fitter records 25 gross, one for repatriation, and 900 for a new plate. "Take the figures to the broker. He can carry what you don\'t have."',"repair-desk","broker")
    e.say("paint-fine","He signs for a sound test. The envelope holds 24 C-bills after repatriation. The old machine is back in the bay.","repair-desk","broker")


def water_and_supper(e):
    e.revise("water-desk")["options"].insert(-1, dict(label="Ask about night water", next=key("water-shift")))
    e.check("water-shift", "water-repeat", "water-offer", condition("contract", "night-water", "paid"))
    e.menu("water-offer", 'The clerk takes you down to the engineer. He puts a finger on the shaking main. "Seventy-five gross. Read the Chain Nine float. Will the infirmary tank last if we seal this joint?"',
           ("Take the night shift", "water-sign"), ("Leave the line running", "water-desk"), art="water-works", cancel="water-desk")
    e.deal("water-sign", "night-water", "accept", "water-read")
    e.check("water-read", "water-choice", "water-walk", *facts(gauge_read=1))
    e.say("water-walk", '"West to the first service bend and south to the low road. Chain Nine is the little house beside the valve. Bring back the reading, then make the call."',
          art="water-works")
    e.menu("water-choice", '"The clinic has half a tank. I can shut this main and save the water, or keep their tap running till dawn and lose what leaks." He holds the wheel between two fingers.',
           ("Keep the clinic tap", "water-loose"), ("Shut the main now", "water-tight"),
           ("Decide later", "water-desk"), art="water-works", cancel="water-desk")
    e.value("water-loose", "water-decision", 1, "water-file")
    e.value("water-tight", "water-decision", 2, "water-file")
    e.objective("water-file", "night-water-job", "complete", "night-water-pay")
    e.deal("night-water-pay", "night-water", "settle", "water-repeat")
    e.check("water-repeat", "water-clinic", "water-sealed", *facts(water_decision=1))
    e.say("water-clinic", 'Seventy-two C-bills after levy. The engineer leaves a basin under the joint. "The clinic has its tap. Vidal would have asked how much I could save. Then she\'d have asked who was using it."',
          "water-desk", "water-works")
    e.say("water-sealed", 'Seventy-two C-bills after levy. The engineer hangs a closed tag on the wheel. "I\'ll ring the nurse to put her on the reserve. Vidal paid for the second tank after the dry year."',
          "water-desk", "water-works")
    e.menu("old-survey", "A tripod stands over a rusty drill head. The foreman's notes put an old supply line toward the dunes. Somebody has crossed out the last waypoint twice.",
           ("Record the old bore", "survey-recorded-check"), ("Read the directions", "survey-reading"),
           ("Leave the hut", "end"), art="water-works")
    e.say("survey-reading", "Back north to the low pipe road. Watch for the valve and the tripod at the turn. Give the survey sheet to the Pipe End engineer. College Mappers can fill this whole sector from one good fix.",
          "old-survey")
    e.check("survey-recorded-check", "survey-copy", "survey-first", *facts(old_bore=1))
    e.mark("survey-first", "survey-copy", "old-bore")
    e.say("survey-copy", "You copy the bore's position and the depth where the drill found water. The engineer at Pipe End can compare it with the new main.", "old-survey")
    e.revise("water-desk")["options"].insert(-1, dict(label="Ask about the old bore",next=key("survey-read-check")))
    e.check("survey-read-check", "survey-payout-check", "survey-lead", *facts(old_bore=1))
    e.say("survey-lead", '"From the Chain Nine road, take the spur past the yellow tripod. There\'s an old bore out there. If you have a college Mapper, lay the sheet against sector marks and see where the line bends."',
          "water-desk", "water-works")
    e.check("survey-payout-check", "survey-reread", "survey-reward", *facts(bore_paid=1))
    e.act("survey-reward", "reward", "survey-receipt", credits=96)
    e.mark("survey-receipt", "survey-reread", "bore-paid")
    e.say("survey-reread", '"That puts the old bore on our side of the low road." The engineer files your position under NINETY-SIX PAID. "Next time the pressure falls I\'ll know where to look."', "water-desk", "water-works")
    e.check("supper-door", "supper-again", "supper-early", *facts(paid=1))
    e.check("supper-again", "supper-cleared", "supper-count", *facts(had_supper=1))
    e.say("supper-cleared", "The plates are gone. The barman uses a folded delivery notice to prop up the clock. It ticks steadily on the slant.", art="clock-supper")
    e.say("supper-early", "The brass split pin over the door catches the light. Inside, someone is trying to set a clock by striking it.", art="clock-supper")
    e.check("supper-count", "supper-menu", "supper-later", condition("contract","last-light","paid"),
            condition("contract","barrel-run","paid"), condition("objective","range-visit","complete"),
            *facts(bearing=1))
    e.menu("supper-later", 'Vondra sets a little brass gear on his plate. "There\'s room. Finish Kade\'s job, get the barrel up to Teo, look through his scope and take a turn at the range. Then tell me what you saw."',
           ("Ask about this place", "supper-story"), ("Leave a place for me", "end"), art="clock-supper")
    e.menu("supper-menu", 'Teo has a hand over the salt cellar. Vondra sets a fourth spoon. "Kade paid. Teo got his barrel. You saw the ridge for yourself. Come and sit down."',
           ("Stay for supper", "supper-mark"), ("Ask about this place", "supper-story"), ("Another evening", "end"), art="clock-supper")
    e.say("supper-story", '"These aprons are heated." Bryan hooks his boot out from under the bench. "Even in summer they say the old coils could fry an egg." "All you need is the sun," says Vondra.', art="clock-supper")
    e.mark("supper-mark", "supper-ready", "had-supper")
    e.say("supper-ready", 'The clock strikes twice. Vondra takes the key out of it. "Good enough till morning." He sends the empty plates down to the kitchen. Pike will have the next job at the north gate.',
          art="clock-supper")
    e.check("gate-post-new", "gate-tomorrow", "gate-post", *facts(had_supper=1))
    e.say("gate-tomorrow", 'Gill checks the duty board. "Pike hasn\'t posted the north-gate shift yet. Keep your papers. The road is open if you want to finish something in town."')


def extend(adventure):
    e = Events(adventure)
    # Preserve the original recovery receipt and its branches. Other paid
    # visits get a fresh work board and routine income directly at Recovery.
    e.revise("office")["options"][2] = dict(label="Find more work", next=key("recovery-work"))
    e.revise("office",text='Pike folds the slip round your college bill. "Mara has work on the board in Shed 03. If you want Teo, follow the lamp round Shed 04 to the night mess." Bryan taps a new ticket against the desk.')
    e.revise("mess", text='Teo Costa draws a battle on a napkin. "That stain? Where the Colonel got me. A hundred buys a Saturday seat. I can vouch for you if you help me get the winch turning."')["options"].insert(-1,dict(label="Ask about the tractor", next=key("tractor-bearings")))
    e.revise("holder",text='Teo taps your ticket. "Good at Limekiln. East from the salt camp, around the chalk ridge. Keep it dry."')
    e.revise("survey-check")["conditions"].append(condition("contract", "clean-paint", "active"))
    e.revise("survey-check", match="any")
    e.revise("survey-keys", text='"Bring the borrowed machine back to its bay first," the clerk says. "The desk will hold your place on the reel."')
    next(o for o in adventure["objectives"] if o["id"]==key("saturday"))["text"] = (
        "Paid range ticket. From the salt camp, follow the chalk road east around the ridge. "
        "Limekiln range is past the observation post."
    )
    e.say("tractor-bearings", '"Shed 02, east door on the south face. Follow the lane behind the sheds. If you can get the motor to live, I\'ll vouch for your seat at Limekiln."', art="teo")
    for block in (college_and_tractor, salt_rescue, limekiln, range_work, services, water_and_supper):
        block(e)

    adventure["variables"].extend(
        dict(id=key(name),name=label,type="counter" if maximum>1 else "boolean",
             initial=0, **(dict(maximum=maximum) if maximum>1 else {}))
        for name,label,maximum in (
            ("practical","College practical signed",1), ("tractor-ready","Teo's tractor running",1),
            ("scout-result","Salt pan outcome",4), ("barrel-route","Limekiln grade used",2),
            ("bearing","Sight line through the ridge",1), ("wreck-bought","Jenner share bought",1),
            ("water-decision","Night water allocation",2), ("old-bore","Survey bore recorded",1),
            ("bore-paid","Bore sheet paid",1), ("had-supper","Shared supper at the Split Pin",1),
            ("freight-crest","Copied the old freight crest",1),
        )
    )
    adventure["objectives"].extend(dict(id=key(name),title=title,text=text,initial="inactive")
        for name,title,text in (
            ("last-light-job","Last Light","Kade's scout is north of the camp road, by the chalk posts. Return to the freight tavern with a report."),
            ("barrel-job","Limekiln barrel","Take the graded road east from the salt camp. At the double crates the safe switchback goes south. Deliver at the gun shed."),
            ("range-visit","Saturday rates","Show a signed range card at Limekiln and try the supervised pass or a bout."),
            ("night-water-job","Night water","Read Chain Nine's float and give the Pipe End engineer your answer before he turns the valve."),
            ("clean-paint-job","Clean paint","Test the old Jenner in the freight bay and copy or strip its painted crest."),
        )
    )
    adventure["contracts"].extend(dict(id=key(name),name=label,objective=key(job),fee=0,
                                        pay=gross,deduction=gross//25)
        for name,label,job,gross in (
            ("last-light","Kade's retainer","last-light-job",125),
            ("barrel-run","Limekiln delivery","barrel-job",350),
            ("night-water","Water works shift","night-water-job",75),
        )
    )
    adventure["people"].extend(
        dict(id=key(name),name=label,identity=f"actor:{index}",attributes=[9,9,10],
             skills=skills,weapon=4,armor=1,**extra)
        for index,(name,label,skills,extra) in enumerate((
            ("mara-crew","Mara",[1,1,1,2,3,4,1],{}),
            ("iona","Iona",[1,2,1,1,1,2,3],{}),
            ("sima","Sima",[1,2,3,2,3,2,1],dict(health=27)),
        ),3)
    )
    adventure["contracts"].append(dict(id=key("clean-paint"),name="Freight inspection",
        objective=key("clean-paint-job"),fee=0,pay=25,deduction=1,mech=JENNER,
        damage_fee=900,price_per_point=300,issue_damage=dict(panel="left_leg",points=1)))
    adventure["shops"] = [dict(id=key("freight-stock"),stock=[JENNER, PHOENIX, THUNDERBOLT])]
    adventure["encounters"] = [
        dict(id=key(name),map=key("limekiln-ring"),party_at=[32,32],practice_mech=THUNDERBOLT,
             completion="scripted",enemies=[dict(kind="mech",definition=JENNER,at=[42,26])] if name=="drill" else [])
        for name in ("drill", "bout-teo", "bout-vondra")
    ]
    # The bouts end early when the marshal sees the opponent down. The
    # deadline exists independently of who has the initiative or control.
    for name in ("bout-teo", "bout-vondra"):
        e.act(name+"-down", "battle_end", "end", "end", result="win")
    adventure["combat_groups"] = [dict(id=key("range-cover"),name="Range marshals",
        encounter=key("drill"),affiliation="friendly",reserve=1,units=[
            dict(kind="mech",definition=MARAUDER,at=[24,25],movement="walk",waypoints=[[31,26]]),
            dict(kind="mech",definition=HAWK,at=[23,19],movement="walk",waypoints=[[26,10]]),
        ])]
    adventure["combat_hooks"] = [
        dict(id=key("drill-start"),encounter=key("drill"),when="start",repeat="once",event=key("drill-call")),
        dict(id=key("drill-flank"),encounter=key("drill"),when="round_end",repeat="once",event=key("drill-cover"),round=2,every=0),
        dict(id=key("drill-stop"),encounter=key("drill"),when="round_end",repeat="once",event=key("drill-whistle"),round=4,every=0),
    ]
    for name,definition,position in (("bout-teo",PHOENIX,[42,28]),("bout-vondra",MARAUDER,[36,20])):
        adventure["combat_hooks"].extend([
            dict(id=key(name+"-check"),encounter=key(name),when="destroyed",repeat="once",
                 event=key(name+"-down"),group=key(name+"-opponent")),
            dict(id=key(name+"-stop"),encounter=key(name),when="round_end",repeat="once",event=key("bout-whistle"),round=8,every=0),
        ])
        # Keep the destruction listener specific to the opposing machine.
        adventure["combat_groups"].append(dict(id=key(name+"-opponent"),name="Saturday opponent",
            encounter=key(name),affiliation="hostile",reserve=0,
            units=[dict(kind="mech",definition=definition,at=position)]))
    return adventure
