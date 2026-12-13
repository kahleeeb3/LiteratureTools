---
status: approved
version: 1
---
# Predicting low foot-traffic areas of indoor floors

## Background
The user works in construction robotics. A robot works inside a building under construction while construction
workers move around it. If the robot's system fails, which can happen at any time, it should move to an area of the
floor with low foot traffic, out of the workers' way. This calls for a way to predict or estimate which parts of a
floor have low foot traffic. The floor plans usually come from the robot's SLAM maps. The sources will serve as
background for designing how the robot picks such a place.

The sources are collected to learn what methods exist for this, what information they need, and how they have been
checked against how people actually move through real spaces. It is not known how much has been written about this for
construction sites specifically, so methods from other indoor settings are included. The goal is a good collection of
papers to learn from, small enough for the user to screen.

## Research questions
- **RQ1** What methods are used to predict or estimate how much foot traffic different areas of an indoor space receive?
- **RQ2** What information do these methods need as input (for example floor plans or robot-built maps, observed
  trajectories, sensor data, schedules or activity information)?
- **RQ3** How have these estimates been compared with how people actually move through real spaces?

Secondary questions, answered from the collected papers where they can be:
- **RQ4** Which of these methods have been applied to construction sites?
- **RQ5** How do mobile robots use estimates of human traffic to choose where to stop, wait or park out of people's way?

## Scope
### Population / context
- In: people walking through indoor spaces of construction sites (buildings under construction)
- In: people walking through public and commercial buildings (offices, hospitals, retail, museums, universities)
- In: people walking through industrial buildings (factories, warehouses, logistics halls)
- In: labs, indoor spaces whose building type is not named, and simulated indoor layouts. A paper tested in several
  settings is in if any of them is in.
- Out: homes and apartments (why: a home differs from a construction site in size, number of people and how they
  move)
- Out: outdoor pedestrian areas such as streets, plazas and campuses (why: the robot works on indoor building floors)
- Out: transit stations and airports (why: large crowds of travellers following timetables, unlike workers moving
  around a building floor)

### Concepts
- In: predicting traffic per area from the floor plan alone (space syntax, visibility or graph analysis, pedestrian
  simulation on the plan)
- In: spatial traffic or occupancy maps built from observed trajectories or sensor data (maps of dynamics, flow or heat
  maps), including maps built by robots
- In: statistical or machine-learning models that predict traffic per area, including how it changes with time of day
  or activity
- In: predicting which areas of a floor workers will occupy or move through from the construction schedule, a BIM
  model or task plans (for example 4D BIM workspace planning)
- In: crowd simulation of everyday movement, when it gives traffic per area of a floor
- In: methods for a robot to choose where to stop, wait or park out of people's way, using human traffic
- In: robot path planning that builds or checks its own prediction of which areas have high or low foot traffic, even
  without choosing a stopping spot
- In: methods that use live sensing as an input, as long as they forecast future traffic per area
- Out: methods that only react to people sensed at that moment, without forecasting traffic per area (why: the robot
  may fail at any time, so its stopping spot must come from a prediction, not from current measurement)
- Out: robot path planning that only uses an existing traffic map without building or checking it (why: RQ1 to RQ3
  are about how the map is made, what it needs and how it was checked)
- Out: evacuation and emergency-egress simulation (why: emergency flows differ from how workers normally move around
  a floor)
- Out: methods that only count or detect people per room, for any purpose such as HVAC, building energy use or space
  use (why: they don't show where people are or walk within a floor)
- Out: construction workspace or site-layout planning that only places equipment, materials or temporary facilities,
  or checks clashes between them, without saying where workers will be (why: it says where things go, not where
  people move or occupy)
- Out: predicting one person's path a few seconds ahead without estimating traffic per area (why: predicts one
  person's next seconds, not traffic per area)

### Application domain
- In: any field, including robotics, construction engineering and management, architecture and building design,
  facility management, and pedestrian and crowd dynamics
- Out: none (why: the method and setting decide whether a paper is on topic, not the field it comes from)

## Eligibility basics
- **Years:** primary studies from 2010 to the search date; reviews and surveys from any year to the search date (why:
  indoor sensing and robot mapping changed around 2010, with cheap lidar and depth cameras, SLAM maps and large
  pedestrian tracking datasets, so newer primary studies use the kind of data the robot has; reviews of any year
  summarize the established methods, including older ones, which newer studies usually compare against)
- **Languages:** English (why: the language the user reads and screens in)
- **Document types:** in: peer-reviewed journal articles, full conference papers (including those a database also
  labels as book chapters), review and survey articles (why conference papers: much robotics work appears only at
  conferences such as ICRA, IROS and RSS); out: book chapters, theses and dissertations, patents, preprints,
  editorials, extended abstracts, posters and workshop abstracts (why: the review wants peer-reviewed papers that
  fully describe a method and how it was checked; these types are not peer reviewed, too short, or mostly repeat work
  published as articles; book chapters are also hard to obtain and cite)

## Databases
- Scopus
- Web of Science Core Collection
- IEEE Xplore (why: full coverage of IEEE robotics and automation conferences and journals)

## Example papers
Optional. Papers expected to be relevant: a check that the search finds the right kind of work. A missing one is a
reason to look at the search, not a requirement. They illustrate the topic; they don't define it.

None given.

## Methods
None. No formal reporting methodology is followed.
