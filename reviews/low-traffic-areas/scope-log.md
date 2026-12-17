# Scope log: low-traffic-areas

The history behind `scope.md`: interview answers and amendments. `scope.md` holds the result; read this file only for the reason behind a decision.

## Decisions
- 2026-12-13: starting description -> "I work in construction robotics. A robot works inside a building under construction, where construction workers move around. If the robot's system fails, it should move to an area of the floor with low foot traffic, out of the workers' way. A failure can happen at any time. So I want to know how to predict or estimate which parts of a floor have low foot traffic. The floor plans usually come from the robot's SLAM maps. I don't know what approaches exist for this, or how much has been written about it for construction sites specifically, so the review should not be limited to the construction field: methods from other indoor settings may apply. I want to learn what methods are used, what information they need, and how they have been checked against how people actually move through real spaces. I don't want to follow a formal reporting methodology; I just want a good collection of papers to learn from, small enough for me to screen."
- 2026-12-13: follow a reporting methodology? -> None (from the starting description)
- 2026-12-13: what will the papers be used for? -> design the robot method (background for how the robot picks a low-traffic place when it fails)
- 2026-12-13: candidate RQs -> methods; information needed; checks against real movement; RQ4 reworded by user to "just if any of these have been used in the construction industry" (changing-layouts wording dropped)
- 2026-12-13: add RQ on how robots use traffic estimates to choose where to stop, wait or park? -> yes
- 2026-12-13: RQ1 to RQ5 wording and order -> as written; RQ4 and RQ5 are secondary, "questions I'm hoping the text will answer", not primary
- 2026-12-13: settings in scope -> construction sites, public/commercial, industrial (homes not picked)
- 2026-12-13: kinds of methods in scope -> layout-based prediction, observation-based maps, learned prediction, robot spot selection; user added: "The stopping points can't be based on current measurement and must be prediction based."
- 2026-12-13: boundary topics to include -> crowd/evacuation simulation in; outdoor pedestrian areas, room occupancy for energy, single-person trajectory prediction out
- 2026-12-13: how should "prediction, not current measurement" limit scope? -> live input OK if the method forecasts future traffic per area; methods that only react to people sensed at that moment are out
- 2026-12-13: reasons for Out items (homes, outdoor areas, room occupancy for energy, single-person trajectory) -> all accepted as drafted; "needs live sensing" dropped from the single-person trajectory reason because live input is now allowed when forecasting
- 2026-12-13: application domain -> robotics, construction, architecture/building, pedestrian dynamics; user: "I don't know that we need to eliminate any particular field", so no field is out
- 2026-12-13: robot path-planning papers that don't choose a stopping spot -> in "as long as they are predicting areas of high or low foot traffic"
- 2026-12-13: publication years -> primary studies from 2010 onward, reviews and surveys from any year. User's reason: "indoor sensing and robot mapping changed around 2010 (cheap lidar and depth cameras, SLAM maps, large pedestrian tracking datasets), so newer primary studies use the kind of data my robot has. Reviews of any year are kept because they summarize the established methods, including older ones, and newer studies usually compare against those methods anyway." User added: "If the search returns very few construction-specific papers, I may lower the start year later." (not a decision yet; would be an amendment)
- 2026-12-13: languages -> English
- 2026-12-13: document types -> in: peer-reviewed journal articles, full conference papers, review or survey articles ("much robotics work appears only at conferences (ICRA, IROS, RSS)"); out: book chapters, theses and dissertations, patents, preprints, editorials, extended abstracts, posters, workshop abstracts ("I want peer-reviewed papers that fully describe a method and how it was checked; these types are either not peer reviewed, too short, or mostly repeat work published as articles")
- 2026-12-13: databases -> Scopus, Web of Science, IEEE Xplore (arXiv not picked)
- 2026-12-13: example papers -> none
- 2026-12-13: breadth check (first ask) -> stopped by the user; asked again on resume
- 2026-12-13: title -> "Predicting low foot-traffic areas of indoor floors" (was "Estimating foot traffic across areas of indoor floors")
- 2026-12-13: narrow the scope now? -> show suggestions
- 2026-12-13: other changes to scope.md? -> none
- 2026-12-13: breadth narrowing -> applied "everyday movement only" (evacuation and emergency-egress simulation out) and "drop travel hubs" (transit stations and airports out); path-planning option unclear to the user, asked again
- 2026-12-13: path-planning papers that only use an existing traffic map without building or checking it -> out (after the option was explained)
- 2026-12-13: papers tested in labs, unnamed or simulated indoor layouts, or several settings -> in; out on setting only when every setting tested is out
- 2026-12-13: room-level occupancy for purposes other than energy (the Out item named a purpose, its reason was about resolution) -> out by resolution: methods that only count or detect people per room, for any purpose
- 2026-12-13: predicting where crews work from the schedule or 4D BIM? -> user: "Really what were concerned about is how people move through a given space or what sections of a space people would be occupying." -> in when it says which areas of the floor workers will occupy or move through; out when it only places equipment, materials or temporary facilities, or checks clashes between them
- 2026-12-13: conference papers also labelled as book chapters -> count as conference papers; papers labelled only as book chapters stay out. User: "I just usually find it difficult to get access to and cite book chapters" (added to the reason)

## Amendments
None.
