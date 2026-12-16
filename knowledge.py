"""The 12 documents for the food bank knowledge base.

Riverside Community Food Bank is a fictional organisation written for this
test task. Every document carries the metadata the improved retriever uses:

  id             stable id, cited in answers
  title          document title
  category       area
  effective_date ISO date the document took effect
  status         "current" or "superseded"
  replaces       the id of the older document this one explicitly replaces,
                 or None. An older passage is only dropped when the newer
                 document names it here.
  topic          the subject, so two versions of one rule can be recognised
"""

DOCUMENTS = [
    {
        "id": "A01",
        "title": "Volunteer handbook",
        "category": "Volunteering",
        "effective_date": "2025-01-20",
        "status": "current",
        "replaces": None,
        "topic": "handbook",
        "text": """Welcome to Riverside Community Food Bank. We are a volunteer-run food bank serving families across Montgomery County.

Opening hours for volunteers are Tuesday and Thursday 9:00 to 16:00, and Saturday 10:00 to 14:00. The warehouse closes to volunteers 30 minutes before the end of each shift so the floor can be swept and the fridges logged.

A shift has four roles: the greeter meets donors at the door, sorters check and box donations, packers fill family boxes for the pantry, and drivers run the home delivery routes. The shift lead is the person in charge for that shift and is the first person to speak to about anything that goes wrong.

Every volunteer completes a registration form and a two-hour induction before their first shift on the floor. The induction covers food safety, manual handling and what to do in a fire.

We ask every volunteer to treat clients, donors and each other with respect. Anyone who does not can be asked to leave a shift, and the volunteer coordinator will follow up afterwards.""",
    },
    {
        "id": "A02",
        "title": "Signing up, shifts and no-shows",
        "category": "Volunteering",
        "effective_date": "2025-02-10",
        "status": "current",
        "replaces": None,
        "topic": "shifts",
        "text": """Sign up at the volunteer portal or with the volunteer coordinator. New volunteers complete the registration form first, then book an induction.

The registration form asks for a name, a phone number, an emergency contact and any access needs. The induction is a two-hour session in the warehouse and covers food safety, manual handling, fire procedure and the role of the shift lead. A volunteer can book shifts once the induction is signed off.

Cancel a shift through the portal at least 24 hours before it starts so someone else can take it. If a volunteer misses three booked shifts without cancelling, the coordinator pauses their portal access and asks them to rebook an induction.

Shifts are not confirmed until the portal shows them as booked. Turning up without a booking is fine if the shift is not full, but the shift lead may ask you to come back another day.""",
    },
    {
        "id": "A03",
        "title": "Youth volunteering policy (2024)",
        "category": "Volunteering",
        "effective_date": "2024-05-01",
        "status": "superseded",
        "replaces": None,
        "topic": "youth",
        "text": """Young people aged 16 and 17 are welcome to volunteer in the warehouse. Once a young volunteer has completed the induction, they may sort donations without a supervising adult present.

Volunteers aged 14 and 15 may help in the pantry with a parent or guardian.

This policy was reviewed in spring 2024 and applied from 1 May 2024.""",
    },
    {
        "id": "A04",
        "title": "Youth volunteering policy (2025)",
        "category": "Volunteering",
        "effective_date": "2025-04-15",
        "status": "current",
        "replaces": "A03",
        "topic": "youth",
        "text": """This policy replaces the youth volunteering policy published on 1 May 2024.

No volunteer under 18 may sort donations unless a supervising adult is present in the same area of the warehouse. The supervising adult must be a registered volunteer aged 18 or over and must be able to see the young volunteer at all times.

Volunteers aged 14 and 15 may pack family boxes in the pantry with a parent or guardian, and may not work in the loading bay.

A young volunteer's parent or guardian signs the consent section of the registration form before the first shift. The shift lead records on the shift sheet which adult is supervising which young volunteer.""",
    },
    {
        "id": "A05",
        "title": "Food safety and temperature sheet",
        "category": "Food safety",
        "effective_date": "2025-06-02",
        "status": "current",
        "replaces": None,
        "topic": "food-safety",
        "text": """Fridge temperatures are logged twice a day, at the start of the first shift and at close. The walk-in fridge must stay at 4°C or below and the freezer at -18°C or colder. Record the reading on the temperature sheet on the fridge door.

If the walk-in fridge reads above 8°C, move the chilled stock to the backup fridge and call the shift lead. Chilled food that has been above 8°C for more than two hours must be discarded and the disposal logged.

Freezer stock that has partly thawed is not refrozen. Label it and put it aside for the shift lead to decide.

Clean and check the temperature probe at the start of every shift. Wipe surfaces with the food-safe sanitiser kept by the sink, and wash hands before handling any food.""",
    },
    {
        "id": "A06",
        "title": "Donation acceptance guidelines",
        "category": "Food safety",
        "effective_date": "2025-03-11",
        "status": "current",
        "replaces": None,
        "topic": "donations",
        "text": """We accept food past its best-before date when the packaging is intact, the cans are not dented and the food has been stored properly. We do not accept food past its use-by date.

We cannot accept home-canned or home-preserved food, opened packaging, damaged or rusty cans, alcohol, or anything that has been stored somewhere warm or damp.

Frozen donations are accepted only if they arrive at -18°C or colder and go straight into the freezer. If there is no freezer space, do not accept frozen food; ask the donor to come back when there is.

Check every donation at the door with the greeter. If you are unsure, ask the shift lead rather than guessing. Log donations of more than ten boxes on the donations sheet.""",
    },
    {
        "id": "A07",
        "title": "Neighbourhood food grant",
        "category": "Funding",
        "effective_date": "2025-07-01",
        "status": "current",
        "replaces": None,
        "topic": "grants",
        "text": """The Neighbourhood Food Grant supports community groups running food projects in Montgomery County. Grants of up to $5,000 are available for equipment, storage and the cost of collecting food.

Applications close on 31 March each year. The grants panel meets in April and decisions are sent by 30 April. A successful group receives half the grant on the decision and half once the project is under way.

Every grant holder reports back within six months of the award with what was bought and how many people the project reached. Groups that do not report cannot apply again the following year.

Apply on the grants page of our website, or ask the volunteer coordinator for a paper form. School food drives can apply, and collected food must meet the donation acceptance rules before it is handed in.""",
    },
    {
        "id": "A08",
        "title": "Warehouse safety and PPE",
        "category": "Safety",
        "effective_date": "2025-05-19",
        "status": "current",
        "replaces": None,
        "topic": "safety",
        "text": """Wear closed-toe shoes in the warehouse. We supply a hi-vis vest for anyone working in the loading bay, and it must be worn whenever the bay door is open.

Only staff with a forklift certificate may drive the forklift. Volunteers under 18 may not operate the forklift or the pallet truck.

Keep the aisles clear and stack boxes no higher than shoulder height. Two people lift anything heavier than 15 kilograms, and use the trolley for crates.

Report a near miss to the shift lead before the end of the shift, and always within 24 hours. A near miss is anything that could have hurt someone, even if nobody was hurt.""",
    },
    {
        "id": "A09",
        "title": "Client choice pantry and privacy",
        "category": "Clients",
        "effective_date": "2025-08-04",
        "status": "current",
        "replaces": None,
        "topic": "clients",
        "text": """The pantry runs as a choice pantry: clients choose the food their household will use. Nobody needs to show ID or proof of income at their first visit. We ask for a name and a household size so we can plan stock, and clients may give only a first name.

Never photograph a client, and never post anything about a client on social media, even with their permission. Do not ask why someone needs the food bank.

Client records are kept for three years and then destroyed. Only the pantry coordinator and the board secretary can see them. Every volunteer signs the confidentiality section of the registration form.

If a client becomes upset, stay calm, do not argue, and ask the shift lead to come over.""",
    },
    {
        "id": "A10",
        "title": "Home delivery routes and drivers",
        "category": "Operations",
        "effective_date": "2025-09-15",
        "status": "current",
        "replaces": None,
        "topic": "deliveries",
        "text": """Home deliveries go out on Wednesday and Friday mornings. Routes for the following week are published on the Friday before, and drivers are assigned on the portal.

Every driver needs a valid driving licence and must show it to the coordinator once a year. We check insurance cover for volunteer driving once a year as well, and a driver whose cover has lapsed does not drive until it is confirmed.

Deliveries are made by two people, one to drive and one to carry boxes to the door. Never enter a client's home; leave boxes at the door and offer to bring them inside the hallway only if the client asks.

Record deliveries on the route sheet, including any client who did not answer. Report a missing box to the shift lead the same day.""",
    },
    {
        "id": "A11",
        "title": "Incident and accident reporting",
        "category": "Safety",
        "effective_date": "2025-10-01",
        "status": "current",
        "replaces": None,
        "topic": "incidents",
        "text": """If someone is injured, tell the shift lead immediately, before anything else. The shift lead decides whether an ambulance is needed and calls 999 if it is.

The shift lead writes an incident report the same day and always within 24 hours. Injuries to volunteers, staff or visitors are recorded in the accident book, which is kept in the office.

If you suspect food poisoning linked to food from the food bank, tell the shift lead straight away. The coordinator reports it to the local health department within 24 hours.

Do not move someone who has fallen from a height or is complaining of neck or back pain. Keep them still and call for help.""",
    },
    {
        "id": "A12",
        "title": "Contacts, complaints and escalation",
        "category": "Contact",
        "effective_date": "2025-11-12",
        "status": "current",
        "replaces": None,
        "topic": "contacts",
        "text": """The volunteer coordinator is the first contact for volunteers: coordinator@riversidefoodbank.example, 01632 960 118, Monday to Friday 9:00 to 17:00.

A complaint from a client, donor or volunteer is acknowledged within two working days and answered within ten working days. Put a complaint in writing to the coordinator, or ask the shift lead to write it down for you.

Anything that involves a safeguarding concern about a child or a vulnerable adult goes to the designated safeguarding lead the same day, not to the general complaints process.

The board meets quarterly and reviews complaints and incidents at each meeting. The annual general meeting is open to volunteers and clients.""",
    },
]
