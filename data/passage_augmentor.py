"""
STEP 1B: Passage Augmentor
Augments raw passages with structured synthetic passages from treaty metadata.
Input:  data/passages.jsonl
Output: data/passages_augmented.jsonl (~1000+ passages)
"""

import json
import os

# ── UPDATE THESE TWO PATHS FOR YOUR MAC ──────────────────────────
OUTPUT_FILE    = "data/passages.jsonl"
AUGMENTED_FILE = "data/passages_augmented.jsonl"
# ─────────────────────────────────────────────────────────────────

TREATIES = [
    {
        "id": "AF17B3193",
        "title": "South Asia Satellite Orbit-Frequency Coordination Agreement",
        "parties": ["India", "Afghanistan"],
        "signed": "September 11, 2017",
        "place": "New Delhi",
        "type": "Bilateral Agreement",
        "domain": "Satellite / Telecom",
        "signatories": [
            "Dr. S. Jaishankar (Foreign Secretary, India)",
            "Mr. Hikmat Khalil Karzai (Deputy Foreign Minister, Afghanistan)"
        ],
        "duration": "Effective from date of signature",
        "key_body": "ITU (International Telecommunication Union)",
        "articles": [
            ("Article 1", "Purpose: perform intersystem orbit-frequency coordination for South Asia Satellite with non-SAARC countries and fulfil ITU regulatory requirements."),
            ("Article 2.1", "The South Asia Satellite will be utilised by SAARC member countries for satellite-based connectivity services."),
            ("Article 2.2", "India designed, built and launched the satellite and will perform all ITU regulatory actions."),
            ("Article 2.3", "Geostationary satellite at 97.3 degrees East, using 13000-13250 MHz uplink and 11200-11450 MHz downlink under ITU RR Appendix 30B."),
            ("Article 2.4", "Satellite operation covered under Indian ITU filing INSAT-KUP-FSS(97.3E)."),
            ("Article 2.5", "Afghanistan agrees to inclusion of its territory in the service area of the South Asia Satellite."),
            ("Article 2.6", "Afghanistan agrees India can convey this agreement to ITU as Notifying Administration on behalf of SAARC countries."),
            ("Article 2.7", "Both countries agree the South Asia Satellite and Afghanistan's national allotment at 50 degrees East can be operated compatibly."),
        ],
        "key_facts": [
            "India is the Notifying Administration for the South Asia Satellite at 97.3 degrees East.",
            "The South Asia Satellite covers all SAARC member countries territories.",
            "The ITU filing reference is INSAT-KUP-FSS(97.3E).",
            "The agreement was signed in New Delhi on September 11, 2017.",
            "Afghanistan's national satellite allotment is at 50 degrees East longitude.",
            "The satellite uses ITU Radio Regulations Appendix 30B provisions.",
            "India designed, built, and launched the South Asia Satellite.",
        ]
    },
    {
        "id": "AF21B3747",
        "title": "Lalander (Shatoot) Dam Construction MoU",
        "parties": ["India", "Afghanistan"],
        "signed": "February 2021",
        "place": "New Delhi",
        "type": "MoU",
        "domain": "Infrastructure / Water",
        "signatories": [
            "Dr. S. Jaishankar (External Affairs Minister, India)",
            "Mohammed Haneef Atmar (Minister of Foreign Affairs, Afghanistan)"
        ],
        "duration": "Seven years or until project completion whichever is earlier",
        "key_body": "National Water Affairs Regulation Authority (NWARA); Joint Project Monitoring Committee (JPMC)",
        "articles": [
            ("Article I", "Construction of rock-filled dam with clay core, Water Treatment Plant, conveyance pipeline, access roads and rehabilitation of irrigation networks for Kabul drinking water."),
            ("Article II", "India appoints Project Management Consultant (PMC). Joint Project Monitoring Committee (JPMC) constituted with Indian and Afghan representation."),
            ("Article III", "India provides technical and financial assistance grants. Funds released through Indian Mission in Kabul to dedicated NWARA bank account based on milestones and PMC certification."),
            ("Article IV", "Afghanistan obligations: appoint Afghan Project Management Team; prepare environmental plan; acquire encumbrance-free project site; provide security for project personnel; issue long-term multiple-entry work visas to Indian personnel."),
            ("Article V", "India obligations: appoint Indian PMC; ensure timely release of funds; provide capacity improvement for Afghan engineers; PMC provides six months operations and maintenance support post-completion."),
            ("Article VI", "JPMC chaired by NWARA Afghanistan and Indian Ambassador meets every six months to review physical progress."),
            ("Article VII", "Afghanistan bears all taxes and customs duties for the project through NWARA."),
            ("Article XI", "MoU enters into force after 30 days from signature. Duration is seven years or project completion whichever is earlier."),
        ],
        "key_facts": [
            "The Lalander Dam will address drinking water needs of Kabul city.",
            "India provides financial and technical assistance grants for the dam.",
            "The project was agreed at the second India-Afghan Strategic Partnership Council on September 11, 2017.",
            "No third country participation without prior mutual consent of both Parties.",
            "The contractor can be Afghan, Indian, or a joint venture with Indian firm as lead partner.",
            "The Joint Project Monitoring Committee meets every six months.",
            "Afghanistan must provide land free of cost and free from encumbrances.",
            "India PMC provides six months operations and maintenance support after completion.",
            "All project assets created in Afghanistan vest with the Afghan government.",
            "Afghanistan provides security for project personnel at no cost to the project.",
        ]
    },
    {
        "id": "AR18B3512",
        "title": "MoU on Cooperation in Diplomatic Studies and Training (FSI-EDA)",
        "parties": ["India", "UAE"],
        "signed": "June 25, 2018",
        "place": "New Delhi",
        "type": "MoU",
        "domain": "Diplomacy / Education / Training",
        "signatories": [
            "Foreign Service Institute (FSI), Ministry of External Affairs, India",
            "Emirates Diplomatic Academy (EDA), UAE"
        ],
        "duration": "Three years, auto-renewable for similar three-year periods; terminable with 90 days written notice",
        "key_body": "Foreign Service Institute (FSI); Emirates Diplomatic Academy (EDA)",
        "articles": [
            ("Article 1", "Cooperation areas: exchange of training programme information; identification of experts; exchange of students, faculty and experts; any other mutually agreed areas."),
            ("Article 2", "Specific project details decided mutually. Protocol on financial terms concluded if necessary."),
            ("Article 3", "MoU in force three years, auto-renewable. Either party may terminate with 90 days written notice. Ongoing projects unaffected by termination."),
            ("Article 4", "Disputes settled amicably through direct mutual consultations between the Parties."),
        ],
        "key_facts": [
            "MoU is between Foreign Service Institute of India and Emirates Diplomatic Academy of UAE.",
            "Emirates Diplomatic Academy is an independent federal entity located in Abu Dhabi.",
            "Signed in New Delhi on June 25, 2018 in English, Hindi and Arabic languages.",
            "Either party can terminate with 90 days written notice.",
            "Termination does not affect ongoing projects.",
            "MoU auto-renews for three-year periods unless terminated.",
            "Cooperation includes exchange of diplomats, students, faculty and experts.",
        ]
    },
    {
        "id": "AR25B4880-1",
        "title": "MoU on Gainful Employment for Dependents of Diplomatic Missions",
        "parties": ["India", "UAE"],
        "signed": "June 10, 2025",
        "place": "Abu Dhabi",
        "type": "MoU",
        "domain": "Employment / Consular / Diplomatic",
        "signatories": [
            "Her Excellency Reem Ebrahim Al Hashimy (Minister of State International Cooperation, UAE)",
            "His Excellency Shri Vikram Misri (Foreign Secretary, India)"
        ],
        "duration": "Five years, auto-renewable; terminable with six months written notice",
        "key_body": "Ministry of Foreign Affairs UAE; Ministry of External Affairs India; respective Embassies",
        "articles": [
            ("Article 1", "Definitions: Members of Diplomatic Mission are employees not nationals of receiving state. Dependents are household members recognised by receiving state. Gainful Employment means income-generating activity in the receiving state."),
            ("Article 2", "Dependents authorised to work per local laws only for duration of member's assignment. Must be recognised as dependent and have necessary qualifications including advanced academic degrees."),
            ("Article 3", "Embassy submits request to host MFA with employer consent letter. Limit of 50 dependents per side with periodic review. Either side may decline without disclosing reasons."),
            ("Article 4", "Civil and administrative immunity does not apply to acts in the course of gainful employment. Criminal immunity remains but sending state shall seriously consider waiving it for criminal offences."),
            ("Article 5", "Dependents subject to taxation and social security of receiving state for matters related to gainful employment."),
            ("Article 6", "Disputes resolved through diplomatic channels by consultations and negotiations."),
            ("Article 7", "MoU valid five years, auto-renewed. Terminable with six months written notice. Amendments by mutual written consent through diplomatic channels."),
        ],
        "key_facts": [
            "Maximum 50 dependents per side allowed to work at any time.",
            "Dependents must have necessary qualifications including advanced academic degrees.",
            "Either side may decline permission to any individual without giving reasons.",
            "Criminal immunity remains but sending state must seriously consider waiving it.",
            "MoU signed in Abu Dhabi on June 10, 2025 in Arabic, Hindi and English.",
            "Authorization is only valid for duration of the diplomatic member's assignment.",
            "MoU is based on Vienna Convention on Diplomatic Relations 1961.",
        ]
    },
    {
        "id": "CH19B3585",
        "title": "MoU on Cooperation in Traditional Medicine (AYUSH-NATCM)",
        "parties": ["India", "China"],
        "signed": "August 12, 2019",
        "place": "Beijing",
        "type": "MoU",
        "domain": "Health / Traditional Medicine",
        "signatories": [
            "Ministry of AYUSH, Republic of India",
            "National Administration of Traditional Chinese Medicine (NATCM), China"
        ],
        "duration": "Five years; renewable for another five years; terminable with six months written notice",
        "key_body": "Ministry of AYUSH India; National Administration of Traditional Chinese Medicine (NATCM) China",
        "articles": [
            ("Article 1", "Mutual cooperation in traditional medicine covering medical services, education, scientific research and culture based on mutual benefit and equality."),
            ("Article 2", "Cooperation on policies, regulations and administration of Traditional Medicine. Promote standardisation and quality and safety evaluation parameters for traditional medicinal products."),
            ("Article 3", "Support collaborative research in identified universities on usage, safety and efficacy of Traditional Medicine. Harmonise pharmacopoeia standards in India and China."),
            ("Article 4", "Provide short-term training opportunities for staff in medical administration, research and medical practitioners."),
            ("Article 5", "Exchange documents and organise bipartite annual conferences alternately in India and China."),
            ("Article 6", "Each Party bears international travel, accommodation and daily allowances. Host country arranges meetings and local transportation."),
            ("Article 7", "Disputes resolved by mutual consultation and negotiations."),
            ("Article 8", "MoU valid five years from signing. Renewable for another five years. Terminable with six months written notice."),
        ],
        "key_facts": [
            "MoU signed in Beijing on August 12, 2019 in Hindi, Chinese and English.",
            "AYUSH stands for Ayurveda, Yoga, Unani, Siddha and Homeopathy.",
            "NATCM is the National Administration of Traditional Chinese Medicine.",
            "Annual conferences alternate between India and China.",
            "MoU promotes harmonisation of pharmacopoeia standards between India and China.",
            "Cooperative research covers usage, safety and efficacy of traditional medicine.",
            "English text prevails in case of any divergence of interpretation.",
        ]
    },
    {
        "id": "GB25B4617",
        "title": "Programme of Cultural Cooperation India-UK 2025-2030",
        "parties": ["India", "United Kingdom"],
        "signed": "May 2, 2025",
        "place": "New Delhi",
        "type": "Cultural Programme",
        "domain": "Culture / Arts / Heritage",
        "signatories": [
            "Gajendra Singh Shekhawat (Minister of Culture, India)",
            "Lisa Nandy (Secretary of State for Culture Media and Sport, UK)"
        ],
        "duration": "Five years 2025-2030; renewable for another five years; terminable with six months notice",
        "key_body": "British Council; Ministry of Culture India; Department for Culture Media and Sport UK",
        "articles": [
            ("Objectives", "Facilitate mutual understanding in arts and culture. Strengthen diasporic relationship and work with diaspora and marginalised communities for social inclusion."),
            ("Areas of Cooperation", "Museums, heritage, film, theatre, performing arts, festivals, crafts, music, literature, publishing, translation, visual arts, design, archives and libraries."),
            ("Digital Technologies", "Support digitisation of museum, archive, library and gallery collections. Explore new digital collaborations for promotion, research and preservation of culture."),
            ("Exhibitions and Collections", "Improve museum and library management, curatorial expertise, marketing, communications and audience outreach. Share technical expertise on conservation."),
            ("Performances and Events", "Encourage arts events in both countries to include works from artists of the other country. Facilitate short-term loan of heritage artefacts during major international cultural events."),
            ("Cultural Property", "Cooperate in protection of cultural heritage. Strengthen fight against illicit trafficking of cultural property consistent with UNESCO Conventions."),
            ("Implementation", "UK: British Council High Commission New Delhi and Department for Culture Media and Sport. India: Ministry of Culture and Cultural Centre in Indian Mission in UK."),
            ("Organisations", "UK organisations include Arts Council England, British Library, British Museum, Natural History Museum, Science Museum Group, Victoria and Albert Museum."),
        ],
        "key_facts": [
            "Signed in New Delhi on May 2, 2025 in Hindi and English.",
            "UK implementing body is the British Council Division at High Commission New Delhi.",
            "Indian implementing body is the Ministry of Culture.",
            "Programme runs from 2025 to 2030.",
            "UK organisations include British Museum, Victoria and Albert Museum, British Library.",
            "British Council works with Wales, Scotland and Northern Ireland on cultural connections.",
            "Programme covers fight against illicit trafficking of cultural property per UNESCO Conventions.",
            "Lisa Nandy is Secretary of State for Culture Media and Sport UK.",
            "Gajendra Singh Shekhawat is Minister of Culture India.",
        ]
    },
    {
        "id": "GB25B4739-1",
        "title": "Arrangement on Sharing of Criminal Record Information (India-UK)",
        "parties": ["India", "United Kingdom"],
        "signed": "December 15, 2025",
        "place": "New Delhi",
        "type": "Arrangement",
        "domain": "Security / Law Enforcement / Criminal Justice",
        "signatories": [
            "Shri Alok Ranjan (Director, National Crime Records Bureau, India)",
            "H.E. Lindy Cameron (British High Commissioner to India)"
        ],
        "duration": "Effective on date of signature; terminable with 90 days written notice",
        "key_body": "National Criminal Records Bureau India; ACRO Criminal Records Office; National Crime Agency; Home Office UK",
        "articles": [
            ("Paragraph 1 - Scope", "Sharing of Criminal History Information, Criminal Conviction records and fingerprints for UK nationals, Indian nationals and Third Country Nationals for Policing or Law Enforcement purposes."),
            ("Paragraph 2 - Definitions", "Competent Authority means organisations authorised to share information. Criminal Conviction is a recorded court decision. Serious Criminal Offence includes sexual offences and violent offences involving children or vulnerable adults."),
            ("Paragraph 3 - Transmission", "All exchanges carried out for Policing or Law Enforcement purposes ordinarily transmitted via INTERPOL by a recognised Law Enforcement agency."),
            ("Paragraph 4 - General", "Requests must relate to an arrest on criminal grounds, an ongoing police investigation, or a legal obligation to protect the vulnerable."),
            ("Paragraph 5 - Third Country Nationals", "Criminal Record Information on Third Country Nationals shared only upon request where sufficient evidence exists of individual having spent time in other Participant's territory."),
            ("Paragraph 6 - Competent Authorities", "India: National Criminal Records Bureau within Ministry of Home Affairs. UK: ACRO Criminal Records Office, National Crime Agency, and Home Office."),
            ("Paragraph 14 - Application", "Arrangement is not legally binding. Differences resolved through mutual consultation."),
            ("Paragraph 16 - Final Dispositions", "Terminable with 90 days written notice. Paragraphs 8 through 12 continue to apply after termination."),
        ],
        "key_facts": [
            "Arrangement signed in New Delhi on December 15, 2025.",
            "India Competent Authority is the National Criminal Records Bureau within Ministry of Home Affairs.",
            "UK Competent Authorities are ACRO Criminal Records Office, National Crime Agency and Home Office.",
            "Criminal records ordinarily transmitted via INTERPOL.",
            "Privacy breach must be notified within 24 hours of becoming aware.",
            "The Arrangement is not legally binding.",
            "Third Country National records shared only upon request with sufficient evidence.",
            "Either Participant can terminate with 90 days written notice.",
            "Arrangement is pursuant to the 2018 MoU between India MHA and UK Home Office.",
        ]
    },
    {
        "id": "LK25B4602",
        "title": "MoU on Cooperation in Digital Transformation (MeitY-MoDE)",
        "parties": ["India", "Sri Lanka"],
        "signed": "April 5, 2025",
        "place": "Colombo",
        "type": "MoU",
        "domain": "Digital Transformation / Technology",
        "signatories": [
            "Santosh Jha (High Commissioner of India to Sri Lanka)",
            "Waruna Sri Dhanapala (Acting Secretary, Ministry of Digital Economy, Sri Lanka)"
        ],
        "duration": "Three years; renewable by mutual written consent; renewal communicated at least three months before expiry",
        "key_body": "Ministry of Electronics and Information Technology (MeitY) India; Ministry of Digital Economy (MoDE) Sri Lanka; Joint Working Group (JWG)",
        "articles": [
            ("Article 1", "Furtherance of Digital Transformation through capacity building, training programmes, exchange of best practices, exchange of public officials and experts, development of pilot or demo solutions."),
            ("Article 2", "Scope includes joint training programmes; exchange of materials on Digital Transformation; joint workshops and conferences; institutional cooperation for e-readiness assessment; cooperation in proven Digital Transformational Solutions; scaling up pilot solutions."),
            ("Article 3", "Joint Working Group (JWG) constituted with each Party designating three members. JWG meets at least once a year to decide and review project plans."),
            ("Article 4", "Selection of trainees and experts is responsibility of seconding Party. Personnel must have working knowledge of English."),
            ("Article 7", "Information exchanged kept confidential per respective laws. Unpublished information not transmitted to third parties without written consent."),
            ("Article 8", "Each Party ensures protection of Intellectual Property Rights. Sole research results owned by that Party alone. Joint research results jointly owned by both Parties."),
            ("Article 10", "MoU is non-binding in nature. Does not create legal or financial obligations under domestic or international law."),
            ("Article 11", "MoU comes into effect from date of signature. Remains in effect three years. Terminable with notice at least three months before expiry."),
        ],
        "key_facts": [
            "MeitY stands for Ministry of Electronics and Information Technology of India.",
            "MoDE stands for Ministry of Digital Economy of Sri Lanka.",
            "Joint Working Group meets at least once a year.",
            "Each Party designates three members to the JWG.",
            "The MoU is non-binding and does not create legal obligations.",
            "Personnel for training must have working knowledge of English.",
            "Digital solutions proven at population scale are shared under this MoU.",
            "Signed at Colombo on April 5, 2025 in English.",
            "Duration is three years with renewal notice at least three months before expiry.",
        ]
    },
    {
        "id": "PA12B0214",
        "title": "Agreement on Cooperation and Mutual Assistance in Customs Matters (India-Pakistan)",
        "parties": ["India", "Pakistan"],
        "signed": "September 21, 2012",
        "place": "Islamabad",
        "type": "Agreement",
        "domain": "Trade / Customs / Law Enforcement",
        "signatories": [
            "Mohinder Singh Badhan (Member Customs, Central Board of Excise and Customs, India)",
            "Mohammad (Federal Board of Revenue, Pakistan)"
        ],
        "duration": "Indefinite; terminable with six months written notice",
        "key_body": "Central Board of Excise and Customs India; Federal Board of Revenue Pakistan; Joint Customs Border Liaison Committees; Joint Customs Cooperation Committee",
        "articles": [
            ("Article 1", "Customs Administration for India is Central Board of Excise and Customs. For Pakistan is Federal Board of Revenue. Customs offence means any breach or attempted breach of Customs law."),
            ("Article 2", "Cooperation on proper application of Customs law; prevention and investigation of Customs offences; resolution of Customs procedural issues; facilitation of legitimate trade."),
            ("Article 3", "Customs Administration may request information for proper assessment of duties including valuation, tariff classification, determination of class and origin of goods."),
            ("Article 4", "Requested Administration provides information when Requesting Administration doubts accuracy of a declaration. Each Customs Administration provides information on ongoing transactions constituting Customs offences."),
            ("Article 13", "Information received used only for purposes of assistance under this Agreement. Treated as confidential with same protection as under national law of receiving Party."),
            ("Article 14", "Assistance may be declined if prejudicial to sovereignty, security, public policy or national interest. Assistance postponed if it will interfere with ongoing investigation or prosecution."),
            ("Article 16", "Joint Customs Border Liaison Committees established at each crossing point. Meet at least once every two months alternately on either side."),
            ("Article 17", "Joint Customs Cooperation Committee oversees proper functioning of Agreement and recommends amicable solutions."),
            ("Article 21", "Agreement in force indefinitely. Terminable with six months written notice. Temporary suspension possible for national security with one month notice."),
            ("Article 22", "Agreement enters into force 15 days after Contracting Parties notify each other that domestic legal requirements fulfilled."),
        ],
        "key_facts": [
            "Customs Administration for India is the Central Board of Excise and Customs.",
            "Customs Administration for Pakistan is the Federal Board of Revenue.",
            "Agreement signed in Islamabad on September 21, 2012 in Hindi and English.",
            "Joint Border Liaison Committees meet at least once every two months.",
            "Requests for assistance must be made in the English language.",
            "Agreement is for indefinite period but terminable with six months notice.",
            "WTO Agreement on GATT 1994 Article VII governs Customs valuation between parties.",
            "Assistance can be declined if prejudicial to national security or public policy.",
            "Temporary suspension possible for national security with one month notice.",
        ]
    },
    {
        "id": "PA72B1578",
        "title": "Simla Agreement on Bilateral Relations (India-Pakistan)",
        "parties": ["India", "Pakistan"],
        "signed": "July 2, 1972",
        "place": "Simla",
        "type": "Agreement",
        "domain": "Peace / Bilateral Relations / Territorial",
        "signatories": [
            "Indira Gandhi (Prime Minister, India)",
            "Zulfikar Ali Bhutto (President, Pakistan)"
        ],
        "duration": "Came into force August 4, 1972 upon exchange of instruments of ratification",
        "key_body": "Governments of India and Pakistan",
        "articles": [
            ("Paragraph 1", "Relations governed by UN Charter principles. Differences settled by peaceful bilateral negotiations. Commitment to peaceful co-existence, respect for territorial integrity and sovereignty, and non-interference in internal affairs."),
            ("Paragraph 2", "Both governments prevent hostile propaganda and encourage information promoting friendly relations."),
            ("Paragraph 3", "Steps to resume communications including postal, telegraphic, sea, land and air links. Promote travel facilities and resume trade and cultural exchange."),
            ("Paragraph 4", "Forces withdrawn to their side of international border. Line of Control in Jammu and Kashmir based on ceasefire of December 17, 1971 shall be respected. Neither side shall seek to alter it unilaterally. Withdrawals completed within 30 days."),
            ("Paragraph 5", "Agreement subject to ratification by both countries per constitutional procedures."),
            ("Paragraph 6", "Both Governments agree Heads will meet again. Representatives will discuss durable peace, normalisation, repatriation of prisoners of war, Jammu and Kashmir settlement and resumption of diplomatic relations."),
        ],
        "key_facts": [
            "Simla Agreement signed on July 2, 1972 at Simla.",
            "Indira Gandhi signed for India and Zulfikar Ali Bhutto signed for Pakistan.",
            "Agreement came into force on August 4, 1972.",
            "Line of Control in Jammu and Kashmir resulted from ceasefire of December 17, 1971.",
            "Neither side shall unilaterally alter the Line of Control in Jammu and Kashmir.",
            "Withdrawal of forces to be completed within 30 days of entry into force.",
            "Agreement requires repatriation of prisoners of war and civilian internees.",
            "Both countries committed to peaceful co-existence and non-interference in internal affairs.",
        ]
    },
    {
        "id": "RU25B4715",
        "title": "Agreement on Temporary Labor Activity of Citizens (India-Russia)",
        "parties": ["India", "Russia"],
        "signed": "December 4, 2025",
        "place": "New Delhi",
        "type": "Agreement",
        "domain": "Labour / Migration / Employment",
        "signatories": [
            "Dr. Subrahmanyam Jaishankar (External Affairs Minister, India)",
            "Mr. Vladimir Kolokoltsev (Minister of Internal Affairs, Russia)"
        ],
        "duration": "Five years; auto-renewed for subsequent five-year periods; terminable with six months notice",
        "key_body": "Ministry of External Affairs India; Ministry of Labour and Employment India; Ministry of Interior Russia; Ministry of Labor and Social Protection Russia; Joint Working Group",
        "articles": [
            ("Article 1", "Regulates temporary labor activity of Indian citizens in Russia and Russian citizens in India. Also applies to workers studying in host Party educational or scientific organizations exercising labor in free time."),
            ("Article 2", "Temporary labor activity means work under employment contract or contract for work on conditions determined by host Party legislation. Worker is citizen of one State legally exercising temporary labor in the other State."),
            ("Article 3", "India competent authorities: Ministry of External Affairs and Ministry of Labour and Employment. Russia: Ministry of Interior, Ministry of Labor and Social Protection, Ministry of Science and Higher Education. Joint Working Group meets at least once a year alternately in India and Russia."),
            ("Article 5", "Workers guaranteed rights provided by host Party legislation for foreign citizens. Workers obliged to respect legislation and rules of stay of the host Party."),
            ("Article 6", "Workers must have work permit. Workers shall not perform paid work outside scope of their permit. Work permit annulled if worker performs unauthorized paid work or concludes contract with another employer."),
            ("Article 8", "Remuneration and working conditions must not be less favorable than those for citizens of host Party for same work."),
            ("Article 9", "If contract terminated early due to employer closure or staff reduction, worker receives compensation and may find new employer if at least 3 months remain on work permit."),
            ("Article 12", "Employer must inform competent authorities of worker's death immediately. Employer organizes repatriation of remains if worker dies due to employer's fault."),
            ("Article 14", "Agreement effective five years, auto-renewed. Terminable with six months notice. Work permits issued during validity remain valid until expiry."),
        ],
        "key_facts": [
            "Agreement signed in New Delhi on December 4, 2025.",
            "India competent authorities are Ministry of External Affairs and Ministry of Labour and Employment.",
            "Russia competent authorities are Ministry of Interior, Ministry of Labor and Social Protection, and Ministry of Science and Higher Education.",
            "Workers cannot perform paid work outside the scope of their work permit.",
            "Work permit is annulled if worker performs unauthorized paid work.",
            "Joint Working Group meets at least once a year alternately in India and Russia.",
            "Workers must have work permit except students exercising temporary labor in free time.",
            "Remuneration and conditions must be equal to or better than those for host Party citizens.",
            "If employer terminates early, worker can find new employer if at least 3 months remain on permit.",
            "Employer must organize repatriation of worker's remains if worker dies due to employer's fault.",
        ]
    },
]

CROSS_TREATY_PASSAGES = [
    "India has signed bilateral agreements with Afghanistan across multiple domains. In 2017 India and Afghanistan signed the South Asia Satellite orbit-frequency coordination agreement. In 2021 India and Afghanistan signed the Lalander Shatoot Dam MoU for drinking water supply to Kabul. Both agreements were signed by Dr. S. Jaishankar representing India.",
    "India has signed two bilateral agreements with the United Arab Emirates. The 2018 MoU between Foreign Service Institute of India and Emirates Diplomatic Academy facilitates cooperation in diplomatic studies and training. The 2025 MoU covers gainful employment for dependents of diplomatic missions allowing up to 50 dependents per side to work in the other country.",
    "India has signed two bilateral arrangements with the United Kingdom in 2025. The Programme of Cultural Cooperation covers arts, museums, heritage, film, theatre, performing arts, festivals, music, literature and cultural property protection from 2025 to 2030. Separately the Arrangement on Sharing of Criminal Record Information facilitates exchange of criminal history data through INTERPOL for law enforcement purposes.",
    "India has signed two agreements with Pakistan spanning five decades. The Simla Agreement signed in 1972 established the Line of Control in Jammu and Kashmir. The 2012 Agreement on Customs Cooperation established cooperation between the Central Board of Excise and Customs of India and the Federal Board of Revenue of Pakistan.",
    "India is the common party in all treaties in this dataset covering diverse domains including satellite telecommunications, infrastructure, diplomatic training, employment, traditional medicine, culture, law enforcement, customs, peace and labour migration. Treaty partners include Afghanistan, UAE, China, United Kingdom, Sri Lanka, Pakistan and Russia from 1972 to 2025.",
    "Treaties signed in 2025 include: India-UAE MoU on Gainful Employment signed in Abu Dhabi in June 2025; India-UK Programme of Cultural Cooperation signed in New Delhi in May 2025; India-UK Criminal Record Information Arrangement signed in New Delhi in December 2025; India-Sri Lanka Digital Transformation MoU signed in Colombo in April 2025; and India-Russia Agreement on Temporary Labor Activity signed in New Delhi in December 2025.",
    "Multiple treaties in this dataset establish Joint Working Groups or Joint Committees. The India-Sri Lanka Digital MoU establishes a Joint Working Group with three members per Party meeting at least once a year. The India-Russia Labour Agreement establishes a Joint Working Group meeting at least once a year. The India-Afghanistan Dam MoU establishes a Joint Project Monitoring Committee meeting every six months. The India-Pakistan Customs Agreement establishes Joint Border Liaison Committees meeting every two months.",
    "The Simla Agreement of 1972 between India and Pakistan established key principles: resolution of differences through peaceful bilateral negotiations, UN Charter principles, respect for territorial integrity and sovereignty, non-interference in each other's internal affairs, and the Line of Control in Jammu and Kashmir based on the December 17, 1971 ceasefire.",
    "Dr. Subrahmanyam Jaishankar has signed multiple agreements in this dataset representing India. He signed as Foreign Secretary in the 2017 India-Afghanistan Satellite Agreement. He signed as External Affairs Minister in the 2021 India-Afghanistan Lalander Dam MoU. He signed as External Affairs Minister in the 2025 India-Russia Agreement on Temporary Labor Activity.",
    "Treaty durations vary significantly in this dataset. The Simla Agreement of 1972 has no fixed term. The India-Pakistan Customs Agreement is indefinite. The India-Russia Labour Agreement is five years with auto-renewal. The India-UAE Employment MoU is five years. The India-China Traditional Medicine MoU is five years. The India-UK Cultural Programme is five years. The India-Sri Lanka Digital MoU is three years. The India-UAE Diplomatic Training MoU is three years. The India-Afghanistan Dam MoU is seven years or project completion.",
    "Several treaties establish dispute resolution mechanisms. The Simla Agreement mandates peaceful bilateral negotiations. The India-Pakistan Customs Agreement has a Joint Customs Cooperation Committee. The India-Sri Lanka Digital MoU mandates mutual consultation only. The India-UAE Diplomatic Training MoU requires direct mutual consultations. The India-Russia Labour Agreement requires negotiation between Parties. None of the MoUs create binding arbitration mechanisms.",
    "The South Asia Satellite described in the 2017 India-Afghanistan Agreement is positioned at 97.3 degrees East longitude as a geostationary satellite. It uses 13000-13250 MHz for uplink and 11200-11450 MHz for downlink. India acts as Notifying Administration under ITU filing INSAT-KUP-FSS(97.3E) on behalf of participating SAARC countries. Afghanistan's national satellite allotment is at 50 degrees East.",
    "Treaties in this dataset that are explicitly non-binding include the India-Sri Lanka Digital Transformation MoU which states it does not create legal or financial obligations under domestic or international law. The India-UK Criminal Records Arrangement also states it is not legally binding. In contrast the Simla Agreement, India-Pakistan Customs Agreement and India-Russia Labour Agreement are legally binding agreements subject to domestic ratification procedures.",
    "India's bilateral treaties in this dataset cover seven partner countries: Afghanistan for satellite and infrastructure cooperation; UAE for diplomatic training and employment; China for traditional medicine; United Kingdom for culture and law enforcement; Sri Lanka for digital transformation; Pakistan for peace and customs; and Russia for labour migration.",
    "Intellectual property provisions appear in some treaties in this dataset. The India-Sri Lanka Digital Transformation MoU has detailed articles covering sole Party research ownership and joint research joint ownership with no assignment to third parties without prior written consent. The India-China Traditional Medicine MoU covers collaborative research and pharmacopoeia harmonisation.",
]


def load_existing_passages():
    passages = []
    if os.path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE) as f:
            for line in f:
                passages.append(json.loads(line))
    return passages


def generate_augmented_passages(existing_passages):
    all_passages = list(existing_passages)
    pid = len(all_passages)

    for treaty in TREATIES:
        tid      = treaty.get("id", "UNKNOWN")
        title    = treaty.get("title", "")
        parties  = treaty.get("parties", [])
        year     = treaty.get("year", "")
        ttype    = treaty.get("type", "")
        domain   = treaty.get("domain", "")
        signed   = treaty.get("signed", "")
        place    = treaty.get("place", "")
        sigs     = treaty.get("signatories", [])
        duration = treaty.get("duration", "")
        key_body = treaty.get("key_body", "")
        articles = treaty.get("articles", [])
        key_facts = treaty.get("key_facts", [])

        parties_str = " and ".join(parties)

        base_meta = {
            "file_id": tid,
            "title": title,
            "countries": parties,
            "year": year,
            "type": ttype,
            "domain": domain,
        }

        # Treaty overview passage
        overview = (
            f"{title} is a {ttype} between {parties_str}, "
            f"signed on {signed} at {place}. "
            f"Domain: {domain}. "
            f"Signed by: {'; and '.join(sigs)}. "
            f"Duration: {duration}. "
            f"Key implementing bodies: {key_body}."
        )
        all_passages.append({**base_meta, "id": f"passage_{pid:04d}",
                              "text": overview, "subtype": "overview"})
        pid += 1

        # Article-level passages
        for art_title, art_text in articles:
            text = (
                f"In the {title} between {parties_str} ({year}), "
                f"{art_title} provides: {art_text}"
            )
            all_passages.append({**base_meta, "id": f"passage_{pid:04d}",
                                  "text": text, "subtype": "article"})
            pid += 1

        # Key fact passages
        for fact in key_facts:
            text = (
                f"Regarding the {title} ({year}) "
                f"between {parties_str}: {fact}"
            )
            all_passages.append({**base_meta, "id": f"passage_{pid:04d}",
                                  "text": text, "subtype": "fact"})
            pid += 1

        # Signatory passages
        for sig in sigs:
            text = (
                f"{sig} signed the {title} on behalf of their government. "
                f"This agreement is between {parties_str}, "
                f"signed in {year} at {place}."
            )
            all_passages.append({**base_meta, "id": f"passage_{pid:04d}",
                                  "text": text, "subtype": "signatory"})
            pid += 1

        # Combined fact pairs for multi-hop reasoning
        for i in range(0, len(key_facts) - 1, 2):
            text = (
                f"Two important facts about the {title} ({year}) "
                f"between {parties_str}: "
                f"First, {key_facts[i]} "
                f"Second, {key_facts[i+1]}"
            )
            all_passages.append({**base_meta, "id": f"passage_{pid:04d}",
                                  "text": text, "subtype": "combined_fact"})
            pid += 1

    # Cross-treaty passages
    for text in CROSS_TREATY_PASSAGES:
        all_passages.append({
            "id": f"passage_{pid:04d}",
            "file_id": "CROSS",
            "title": "Cross-Treaty Analysis",
            "countries": ["India"],
            "year": "multiple",
            "type": "Analysis",
            "domain": "Geopolitical / Multi-domain",
            "text": text,
            "subtype": "cross_treaty"
        })
        pid += 1

    # Q&A style declarative passages
    QA_TEMPLATES = [
        ("who_signed",   "The {title} was signed by {signatories}."),
        ("when_where",   "The {title} was signed on {signed} at {place}."),
        ("duration",     "The {title} between {parties} has a duration of: {duration}."),
        ("implementing", "The key implementing bodies for the {title} are: {key_body}."),
        ("domain_type",  "The {title} covers the domain of {domain}. It is a {type} between {parties} signed in {year}."),
    ]
    for treaty in TREATIES:
        tid      = treaty.get("id", "UNKNOWN")
        title    = treaty.get("title", "")
        parties  = treaty.get("parties", [])
        year     = treaty.get("year", "")
        ttype    = treaty.get("type", "")
        domain   = treaty.get("domain", "")
        signed   = treaty.get("signed", "")
        place    = treaty.get("place", "")
        sigs     = treaty.get("signatories", [])
        duration = treaty.get("duration", "")
        key_body = treaty.get("key_body", "")

        base_meta = {
            "file_id": tid,
            "title": title,
            "countries": parties,
            "year": year,
            "type": ttype,
            "domain": domain,
        }

        for subtype, template in QA_TEMPLATES:
            text = template.format(
                title=title,
                signatories="; ".join(sigs),
                signed=signed,
                place=place,
                parties=" and ".join(parties),
                duration=duration,
                key_body=key_body,
                domain=domain,
                type=ttype,
                year=year,
            )
            all_passages.append({**base_meta, "id": f"passage_{pid:04d}",
                                  "text": text, "subtype": f"qa_{subtype}"})
            pid += 1

    return all_passages


if __name__ == "__main__":
    print("=" * 60)
    print("STEP 1B: Augmenting passages")
    print("=" * 60)

    existing = load_existing_passages()
    print(f"  Loaded {len(existing)} existing passages from Step 1A")

    all_passages = generate_augmented_passages(existing)

    # Breakdown by subtype
    from collections import Counter
    types = Counter(p.get("subtype", "raw") for p in all_passages)
    print(f"\n  Passage breakdown by type:")
    for t, c in sorted(types.items()):
        print(f"    {t:<25} : {c}")

    # Write output
    os.makedirs(os.path.dirname(AUGMENTED_FILE), exist_ok=True)
    with open(AUGMENTED_FILE, 'w', encoding='utf-8') as f:
        for p in all_passages:
            f.write(json.dumps(p) + '\n')

    print(f"\n{'=' * 60}")
    print(f"Total passages (augmented) : {len(all_passages)}")
    print(f"Output written to          : {AUGMENTED_FILE}")