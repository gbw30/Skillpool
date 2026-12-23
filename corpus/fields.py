"""What the larger corpus adds to generate.py: ten more fields of work inside the same company,
more kinds of project for the first ten teams, more code names, and the project emails.

The keys are the ones described above TEAMS in generate.py. A `hop` or `said` tool may appear
nowhere else in either file; generate.py checks that and stops if one does.
"""
MORE_TEAMS = {
    "Legal and Compliance": dict(
        titles=["Corporate Counsel", "Paralegal", "Compliance Officer", "Contracts Manager"],
        skills=["Contract Drafting", "Legal Research", "Regulatory Compliance", "Litigation Support", "Intellectual Property", "Data Privacy", "Due Diligence", "Employment Law", "Policy Writing"],
        themes=["Contract Overhaul", "Trademark Filing", "Privacy Program", "Supplier Agreement Review", "Ethics Training"],
        hop=["Westlaw", "Relativity"], said="Ironclad", field="Law", cert="Certified Compliance and Ethics Professional credential",
        roles=["lead counsel", "contract reviewer", "compliance lead", "case coordinator"],
        tasks=["the clause library", "the filing deadline list", "the policy draft", "the risk memo", "the signature tracker"],
        bullets=[
            "Negotiated more than two hundred supplier contracts, leaning on {s}.",
            "Prepared the company for a regulator's visit that closed with no findings.",
            "Cut contract turnaround from three weeks to six days with better templates and {s}.",
            "Advised managers on disputes before they became claims.",
            "Built the register the board uses to follow open legal risks, drawing on {s}.",
        ],
        brief="matter-brief", recap="matter-summary", opening="The {name} review covered {n} agreements.",
    ),
    "Supply Chain and Logistics": dict(
        titles=["Logistics Coordinator", "Demand Planner", "Procurement Specialist", "Warehouse Manager"],
        skills=["Inventory Management", "Demand Forecasting", "Procurement", "Freight Planning", "Customs Clearance", "Warehouse Operations", "Supplier Management", "Route Planning", "Excel"],
        themes=["Warehouse Relocation", "Carrier Tender", "Cold Chain Upgrade", "Returns Overhaul", "Port Delay Response"],
        hop=["Kinaxis", "FourKites"], said="Coupa", field="Supply Chain Management", cert="CSCP",
        roles=["logistics lead", "buyer", "inventory planner", "warehouse contact"],
        tasks=["the carrier scorecard", "the stock count", "the customs paperwork", "the slotting plan", "the supplier shortlist"],
        bullets=[
            "Kept eleven warehouses stocked through a port strike, relying on {s}.",
            "Cut freight cost per unit by an eighth with better {s}.",
            "Ran a yearly count of forty thousand items with an error rate under one percent.",
            "Moved a distribution center over one weekend without a missed order.",
            "Brought late deliveries down by half, drawing on {s}.",
        ],
        brief="operations-brief", recap="delivery-review", opening="The {name} review covered {n} shipments.",
    ),
    "Manufacturing": dict(
        titles=["Process Engineer", "Quality Inspector", "Production Supervisor", "Maintenance Technician"],
        skills=["Lean Manufacturing", "Six Sigma", "CNC Machining", "Quality Control", "Preventive Maintenance", "Welding", "Root Cause Analysis", "Production Scheduling", "AutoCAD"],
        themes=["Line Changeover", "Scrap Reduction", "Press Retrofit", "Night Shift Launch", "Packaging Trial"],
        hop=["Ignition SCADA", "Minitab"], said="Mastercam", field="Industrial Engineering", cert="Six Sigma Black Belt",
        roles=["line lead", "quality lead", "maintenance lead", "process owner"],
        tasks=["the changeover checklist", "the downtime log", "the first article inspection", "the tooling order", "the shift handover sheet"],
        bullets=[
            "Raised output on the oldest line by a third without new machines, using {s}.",
            "Ran a floor of sixty people over two shifts.",
            "Brought scrap from six percent to under two, leaning on {s}.",
            "Trained operators on a new press and signed off every one of them.",
            "Kept planned downtime inside its window for a full year through {s}.",
        ],
        brief="process-plan", recap="line-review", opening="The {name} review covered {n} production runs.",
    ),
    "Research and Laboratory": dict(
        titles=["Research Scientist", "Laboratory Technician", "Microbiologist", "Analytical Chemist"],
        skills=["PCR", "Chromatography", "Mass Spectrometry", "Cell Culture", "Experimental Design", "Statistical Analysis", "Scientific Writing", "Microscopy", "MATLAB"],
        themes=["Assay Validation", "Shelf Life Study", "Enzyme Screen", "Reference Library", "Lab Accreditation"],
        hop=["Benchling", "LabWare"], said="ChemDraw", field="Biochemistry", cert="Good Laboratory Practice certificate",
        roles=["principal investigator", "bench lead", "sample coordinator", "method reviewer"],
        tasks=["the sample log", "the protocol revision", "the calibration run", "the stability report", "the control batch"],
        bullets=[
            "Designed the assay the quality team now runs every day, built on {s}.",
            "Published four papers, two as first author, on results from {s}.",
            "Kept a shared laboratory inspection-ready for three years.",
            "Shortened sample turnaround from nine days to four, relying on {s}.",
            "Supervised two graduate interns through their first projects.",
        ],
        brief="study-plan", recap="study-report", opening="The {name} study ran {n} samples.",
    ),
    "Health and Safety": dict(
        titles=["Occupational Health Nurse", "Safety Officer", "Physiotherapist", "Industrial Hygienist"],
        skills=["First Aid", "Risk Assessment", "Case Management", "Ergonomics", "Patient Care", "Incident Investigation", "Health Education", "Emergency Planning", "Triage"],
        themes=["Clinic Opening", "Injury Prevention", "Vaccination Drive", "Fire Drill Program", "Return to Work Plan"],
        hop=["Cority", "Epic Systems"], said="Intelex", field="Nursing", cert="Registered Nurse license",
        roles=["clinical lead", "safety lead", "site contact", "case coordinator"],
        tasks=["the hazard register", "the clinic rota", "the drill timetable", "the exposure survey", "the supply restock"],
        bullets=[
            "Ran an on-site clinic for eleven hundred staff, with {s} at the center of it.",
            "Cut lost-time injuries by forty percent in two years through {s}.",
            "Looked after a caseload of ninety returning workers.",
            "Rewrote the emergency plan and tested it at four sites, drawing on {s}.",
            "Taught monthly sessions that people came back to.",
        ],
        brief="program-plan", recap="outcomes-report", opening="The {name} report covered {n} visits.",
    ),
    "Facilities and Construction": dict(
        titles=["Facilities Manager", "Site Supervisor", "Electrician", "Architectural Designer"],
        skills=["Building Maintenance", "Blueprint Reading", "Electrical Installation", "HVAC", "Site Supervision", "Cost Estimating", "AutoCAD", "Permit Applications", "Space Planning"],
        themes=["Office Fit-Out", "Roof Replacement", "Loading Dock Extension", "Accessibility Upgrade", "Generator Installation"],
        hop=["Procore", "Revit"], said="Bluebeam", field="Civil Engineering", cert="OSHA 30 card",
        roles=["site lead", "design lead", "trades coordinator", "permit contact"],
        tasks=["the punch list", "the permit package", "the floor plan", "the contractor schedule", "the lift inspection"],
        bullets=[
            "Delivered a forty-room refit on budget, relying on {s}.",
            "Looked after nine buildings and every contractor who worked in them.",
            "Took an extension from drawings to handover in seven months, with {s} doing much of the work.",
            "Kept a live site open to staff while the work went on around them.",
            "Lowered the energy bill by a fifth after a review of {s}.",
        ],
        brief="works-brief", recap="handover-report", opening="The {name} works took {n} days on site.",
    ),
    "Energy and Sustainability": dict(
        titles=["Sustainability Analyst", "Energy Engineer", "Environmental Scientist", "Carbon Accounting Specialist"],
        skills=["Carbon Accounting", "Energy Auditing", "Environmental Impact Assessment", "GIS", "Solar Design", "Waste Reduction", "Sustainability Reporting", "Water Quality Testing", "Data Analysis"],
        themes=["Solar Rollout", "Emissions Baseline", "Zero Waste Pilot", "Wetland Survey", "Fleet Electrification"],
        hop=["PVsyst", "EnergyPlus"], said="OpenLCA", field="Environmental Science", cert="LEED Green Associate credential",
        roles=["sustainability lead", "field lead", "reporting owner", "energy analyst"],
        tasks=["the meter readings", "the emissions inventory", "the site survey", "the grant application", "the disclosure draft"],
        bullets=[
            "Measured the footprint of thirty sites for the first time, using {s}.",
            "Won two public grants worth half a million together.",
            "Halved waste sent to landfill in eighteen months, leaning on {s}.",
            "Wrote the yearly environmental report that investors read.",
            "Mapped every stream and drain around a plant before building began, relying on {s}.",
        ],
        brief="field-plan", recap="impact-report", opening="The {name} report covered {n} sites.",
    ),
    "Education and Training": dict(
        titles=["Instructional Designer", "Corporate Trainer", "Curriculum Developer", "Education Coordinator"],
        skills=["Instructional Design", "Curriculum Development", "Classroom Teaching", "Assessment Design", "Workshop Facilitation", "Coaching", "E-Learning Development", "Mentoring", "Public Speaking"],
        themes=["Apprenticeship Scheme", "Course Library", "Language Lessons", "School Partnership", "Certification Track"],
        hop=["Moodle", "Articulate Storyline"], said="Camtasia", field="Education", cert="State teaching license",
        roles=["program lead", "course author", "facilitator", "assessment lead"],
        tasks=["the lesson plans", "the learner survey", "the workshop slides", "the assessment rubric", "the enrollment list"],
        bullets=[
            "Taught secondary school science for five years before moving into companies.",
            "Built a course library that nine hundred people finished, with {s} behind it.",
            "Raised first-time pass rates from sixty to eighty-five percent through {s}.",
            "Ran weekly workshops in three countries.",
            "Turned a two-day class into six short lessons people actually finish, using {s}.",
        ],
        brief="course-outline", recap="learning-review", opening="The {name} review followed {n} learners.",
    ),
    "Food and Hospitality": dict(
        titles=["Executive Chef", "Event Planner", "Catering Manager", "Food Safety Specialist"],
        skills=["Menu Planning", "Food Safety", "Event Planning", "Kitchen Management", "Catering", "Budget Control", "Guest Relations", "Nutrition", "Vendor Negotiation"],
        themes=["Canteen Reopening", "Annual Gala", "Allergen Labelling", "Seasonal Menu", "Visitor Center Launch"],
        hop=["Cvent", "MarketMan"], said="Resy", field="Hospitality Management", cert="ServSafe Manager certificate",
        roles=["event lead", "kitchen lead", "guest services contact", "food safety owner"],
        tasks=["the tasting notes", "the seating plan", "the allergen sheet", "the delivery timetable", "the staffing rota"],
        bullets=[
            "Served six hundred meals a day from one kitchen, relying on {s}.",
            "Planned a three-day conference for two thousand guests, with {s} at its core.",
            "Passed nine hygiene inspections in a row with top marks.",
            "Cut food waste by a third by reworking orders and {s}.",
            "Trained a brigade of fourteen, five of whom now run kitchens of their own.",
        ],
        brief="event-brief", recap="service-review", opening="The {name} review covered {n} services.",
    ),
    "Media and Public Affairs": dict(
        titles=["Video Producer", "Journalist", "Public Relations Manager", "Translator"],
        skills=["Video Editing", "Journalism", "Media Relations", "Photography", "Spanish Translation", "Speech Writing", "Crisis Communication", "Copy Editing", "Podcast Production"],
        themes=["Documentary Series", "Press Tour", "Town Hall Broadcast", "Community Newsletter", "Archive Digitization"],
        hop=["DaVinci Resolve", "Cision"], said="Audacity", field="Journalism", cert="Accreditation in Public Relations",
        roles=["producer", "press lead", "editor", "community contact"],
        tasks=["the shot list", "the press kit", "the interview transcript", "the translation pass", "the broadcast schedule"],
        bullets=[
            "Reported on local government for a daily paper, where {s} was the job.",
            "Produced a twelve-part series watched by a quarter of a million people, using {s}.",
            "Handled the press during a product recall and kept the facts straight.",
            "Edited everything the leadership team published for three years, drawing on {s}.",
            "Brought an archive of nine thousand photographs online.",
        ],
        brief="production-brief", recap="coverage-report", opening="The {name} report covered {n} broadcasts and articles.",
    ),
}

MORE_THEMES = {
    "Platform Engineering": ["Disaster Recovery Test", "API Gateway", "Cost Cleanup", "Build Speedup"],
    "Web and Mobile": ["Search Redesign", "Offline Mode", "Account Settings", "Accessibility Fixes"],
    "Data and Analytics": ["Demand Model", "Metrics Catalog", "Survey Analysis", "Fraud Signals"],
    "Security and IT": ["Phishing Drill", "Backup Audit", "Badge System", "Password Reset Rework"],
    "Product and Design": ["Onboarding Study", "Icon Library", "Beta Program", "Checkout Interviews"],
    "Marketing": ["Trade Show", "Customer Stories", "Referral Program", "Website Relaunch"],
    "Sales and Partnerships": ["Reseller Launch", "Territory Plan", "Bid Response", "Loyalty Offer"],
    "Finance": ["Audit Preparation", "Payroll Move", "Lease Review", "Forecast Refresh"],
    "People": ["Benefits Refresh", "Internship Program", "Manager Coaching", "Engagement Survey"],
    "Customer Support": ["Phone Line Upgrade", "Ticket Triage", "Feedback Loop", "Weekend Coverage"],
}

MORE_CODENAMES = (
    "Acorn Alder Amber Arbor Aspen Aurora Badger Basalt Birch Bramble Canyon Cedar Clover Comet Copper Coral "
    "Crane Cypress Dune Eagle Elm Fern Flint Fjord Garnet Gull Hazel Heron Hickory Horizon Iris Ivory Jade Kelp "
    "Lagoon Lantern Larch Laurel Linden Lotus Magnolia Maple Marble Marsh Mesa Mulberry Nectar Oak Opal Orchid "
    "Osprey Otter Pebble Pine Plover Poppy Prairie Quail Reef Ridge Robin Rowan Saffron Sage Sequoia Sparrow "
    "Spruce Sterling Tamarack Thistle Thunder Topaz Trillium Tulip Walnut Wren"
).split()

MORE_FIRST = (
    "Abena Adrian Agnes Ahmed Akira Alice Anders Anton Astrid Ayumi Benedikt Bianca Boris Bruno Catalina Chidi "
    "Cyrus Dalia Darius Dmitri Dorothy Edgar Eleni Esther Ewa Farid Florence Gareth Georgia Goran Greta Gustavo "
    "Harriet Helena Henrik Ibrahim Imani Irina Jakub Joanna Jorge Kamala Katarina Kofi Lena Linh Lorenzo Magnus "
    "Marcus Mariam Martha Mehmet Milan Mira Nasser Ngozi Oscar Otto Pablo Petra Quentin Ravi Renata Ruth Salma "
    "Sergio Simone Stefan Sunita Tamar Theo Ursula Vikram Wanda Ximena Yusra Zanele"
).split()
MORE_LAST = (
    "Achebe Aguilar Ahmadi Alvarez Amari Aydin Baker Bauer Bergman Bose Brennan Cabrera Campbell Carvalho Chopra "
    "Cisneros Contreras Dang Das Delgado Demir Dogan Edwards Engel Farouk Ferrari Flores Fontaine Fujita Gallagher "
    "Georgiou Goldberg Gomez Greco Guerrero Hoang Hoffman Horvat Hughes Ibarra Iyer Jimenez Kato Keller Khan "
    "Khoury Kovacs Lambert Laurent Lindberg Mancini Mansour Marino Mazur Mohamed Molina Murphy Mwangi Nair Navarro "
    "Nielsen Nkosi Obi Oconnor Oduya Ozturk Pacheco Papadakis Phillips Quispe Rao Richter Rivera Romano Rosen "
    "Salazar Santos Schneider Shah Shapiro Sorensen Stewart Takahashi Tiwari Toure Ueda Valdez Varga Vega Walker "
    "Watanabe Wojcik Yang Yusupov Zamora Ziegler"
).split()


# --- project emails ---------------------------------------------------------------
# One per kind. Each gets what it needs from `write_email` below and returns (subject, body lines).
# {a} is the sender's own name as signed, {b} the reader's first name, {c} a third person on the
# project (always one who is really on it), {name} the project, {task} and {task2} pieces of work,
# {skill} a skill the project's brief lists.

EMAILS = {
    "status": ("{name}: where we are", [
        "Hi {b},", "A short update on {name}. I finished {task} yesterday, and {c} is about halfway through {task2}.",
        "The {skill} side is on schedule. I do not see anything that moves the end date.", "I will write again next week."]),
    "blocker": ("{name}: stuck on {task}", [
        "Hi {b},", "I am blocked on {task} for {name}. I need a decision from you before Thursday, or we lose the week.",
        "{c} has the background if you want a second opinion.", "The choice is between waiting for the full numbers and going ahead with what we have. I would go ahead."]),
    "handover": ("{name}: handing over {task}", [
        "Hello {b},", "From Monday, {c} takes over {task} on {name} from me.",
        "The notes are in the project folder and the open questions are at the top. I keep {task2}.", "Please copy {c} on anything new."]),
    "review": ("{name}: comments on {task}", [
        "Hi {b},", "I read {task} for {name}. We are close. Two things before it goes out:",
        "1. The {skill} section assumes everyone was at the first meeting. Two lines of background would fix that.",
        "2. {c} should check the figures on the last page.", "Otherwise I am happy with it."]),
    "schedule": ("{name}: moving the review", [
        "Hi {b},", "Can we move the {name} review to the afternoon? {c} is travelling in the morning and should be there.",
        "I would like twenty minutes on {task} and the rest on {task2}."]),
    "budget": ("{name}: budget question", [
        "Hi {b},", "The {name} budget has room for one more month at the current rate.",
        "The part I am unsure about is the time spent on {task}: twice the hours we planned.",
        "{c} and I went through the invoices this morning and they are correct. Shall I ask for more, or do we trim {task2}?"]),
    "thanks": ("{name}: thank you", [
        "Dear {b},", "Thank you for {task} last week. It got {name} over the hardest part.",
        "{c} told me how late you stayed. Please take Friday afternoon off.", "I have said the same to your manager."]),
    "risk": ("{name}: one risk to watch", [
        "Hi {b},", "One thing on {name} worries me. We depend on {task}, and only {c} knows how it was done last time.",
        "Could you sit in on the next round, so there are two of you?", "I have added it to the risk list with my name against it."]),
    "decision": ("{name}: what we decided", [
        "Hello {b},", "To confirm what we agreed about {name} today:", "- {c} owns {task} until the end of the project.",
        "- I own {task2}.", "- Nothing changes on the {skill} side.", "Tell me by tomorrow if you remember it differently."]),
    "request": ("{name}: a favor", [
        "Hi {b},", "Could you spare an hour for {name} this week? {c} is putting together {task} and would value your view.",
        "No preparation needed. {c} will bring a draft."]),
    "delay": ("{name}: new date for {task}", [
        "Hi {b},", "We will be four days late with {task} for {name}. The supplier sent the wrong file and we only noticed today.",
        "{c} is on the phone with them now. Nothing else moves, {task2} included."]),
    "close": ("{name}: closing out", [
        "Hello {b},", "We are nearly done with {name}. What is left is {task}, which {c} will finish on Wednesday.",
        "After that I will close the folder. If you still need something from it, take a copy this week.", "It has been a good project to work on."]),
}


def write_email(rng, kind: str, project: dict, year: int, spec: dict, people: tuple, roles: dict, written, surface, company: str) -> tuple:
    """(lines, who is written how) for one email. `written` spells a skill, `surface` writes the third person."""
    sender, reader, third = people
    subject, body = EMAILS[kind]
    first = lambda p: p["name"].split()[0]
    task, task2 = rng.sample(spec["tasks"], 2)
    core = [s for s in project["skills"] if s != project["hopSkill"]]
    c = surface(third)
    words = dict(b=first(reader), c=c, name=project["name"], task=task, task2=task2, skill=written(rng.choice(core)))

    fill = lambda line: line.format(**words)

    lines = [
        f"From: {sender['name']} <{sender['email']}>", f"To: {reader['name']} <{reader['email']}>",
        f"Date: {year}-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}", f"Subject: {fill(subject)}", "",
    ]
    for line in body:
        lines += [fill(line), ""]
    lines += [rng.choice(["Best,", "Thanks,", "Regards,"]), sender["name"], f"{roles[sender['key']]}, {project['name']}", company]
    return lines, [(sender, [sender["name"]]), (reader, [reader["name"], first(reader)]), (third, [c])]
