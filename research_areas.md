# Research Areas

## 1. robot-hazards

Buildings under construction are shared by workers on foot and mobile ground robots. A robot that fails and stops where it stands may block a walkway or work zone, where workers could trip over it, collide with it, or have to detour around it. This topic examines whether stationary objects and equipment endanger or disrupt construction workers, and therefore whether moving a failed robot out of the way is better justified than leaving it in place. It covers same-level trips, struck-by incidents, and obstructed walkways; falls from height are out of scope.

- **RQ1** To what extent do obstructions in walkways and work zones contribute to same-level trips and struck-by incidents on construction sites?
- **RQ2** What hazards have been reported or anticipated when ground robots share space with construction workers, and how do they differ between moving and stationary robots?
- **RQ3** How do blocked walking paths and work zones affect worker safety and productivity?
- **RQ4** Under what conditions does a stopped robot pose a greater risk than a robot that travels a short distance after a failure?

## 2. robot-failures

Ground robots, including quadrupeds such as the Boston Dynamics Spot, can be used for tasks that require them to travel through buildings under construction. During these tasks a robot may fail in ways that stop its mission but leave it able to sense its immediate surroundings and walk. One example is global localization error, where the robot no longer knows its position on the building map and must rely on odometry, an estimate of its motion that becomes less accurate as it travels. This topic examines what these robots do on site, how they fail, and what they can still do safely afterward.

- **RQ1** What tasks do ground robots, particularly quadrupeds, perform on indoor construction sites, and what routes do those tasks require?
- **RQ2** What failure modes are reported for autonomous ground robots, and how are they classified and detected?
- **RQ3** Which of these failures leave local perception and locomotion intact?
- **RQ4** How often, and under what conditions, does global localization fail in indoor environments that change over time, such as construction sites?
- **RQ5** How quickly does odometry error grow with distance traveled by a legged robot once global localization is lost?

## 3. fallback-procedures

A fallback procedure is the set of actions an autonomous system takes after a failure to reach a safer state. It may stop in place, move somewhere safer, signal for help, or shut down. Related ideas appear in mobile robotics as fail-safe or fault-tolerant behavior, and in automated driving as the minimal risk condition. This topic examines existing fallback procedures and whether they suit a fully autonomous ground robot that fails inside a building under construction, can still sense its surroundings and walk, and must avoid obstructing nearby workers.

- **RQ1** What fallback procedures exist for mobile robots and automated vehicles, and what failures do they address?
- **RQ2** What criteria determine whether a failed system should stop in place or move to another location?
- **RQ3** How are limits on travel distance or time after a failure set and justified?
- **RQ4** What should a system do once it reaches its fallback state, such as sit, signal, or power off?
- **RQ5** What gaps remain in fallback procedures for robots that operate indoors around people without human assistance?

## 4. fallback-locations

When an autonomous ground robot fails inside a building under construction, it may need to move a short distance to a place where it will not obstruct workers. Such a place is called a fallback location. One possible criterion is low foot traffic, but a quiet area could still be unsuitable if it blocks an exit or lies near a hazard. This topic examines what makes a location suitable and how suitable locations can be identified in advance from a known, fixed map of the floor. Candidate methods include pedestrian simulation, observed movement data, and analysis of floor plan geometry, with none assumed to be best.

- **RQ1** What criteria make a location suitable for a robot to stop, wait, or park near people?
- **RQ2** What methods are used to identify areas of low foot traffic in indoor spaces, and how do they compare?
- **RQ3** What data and assumptions does each method require, and which are feasible for a building under construction?
- **RQ4** How can candidate locations be ranked and selected when travel distance is limited and no ideal location is within reach?

## 5. worker-movement

Simulating how people move through a building can help predict which areas are busy and test how a stopped robot affects the people around it. Many pedestrian models represent people walking toward a destination, whereas construction workers may also linger at work zones, carry materials, and follow task sequences. This topic examines how workers move on indoor construction sites and which simulation models can represent that movement credibly.

- **RQ1** How do workers move through indoor construction sites, and how does this differ from general pedestrian movement?
- **RQ2** What models are used to simulate pedestrian or worker movement indoors, and what are their strengths and limitations for construction settings?
- **RQ3** What parameter values, such as walking speed, personal space, and dwell time, are used in these models, and what evidence supports them?
- **RQ4** How are these models validated, and what real-world data does validation require?

## 6. fallback-evaluation

An autonomous ground robot that fails inside a building under construction may carry out a fallback procedure, meaning it moves a short distance to a location chosen to keep it out of the workers' way. Showing that this helps requires measuring how much the robot disrupts workers and comparing the result with simpler alternatives, such as stopping in place. This topic examines how such a procedure can be evaluated fairly and reproducibly in simulation.

- **RQ1** What metrics are used to measure how a robot or obstacle disrupts the movement and work of nearby people?
- **RQ2** What baseline behaviors should a fallback procedure be compared against?
- **RQ3** What experimental designs, including scenarios, number of runs, and statistical tests, are used to evaluate robot behavior around simulated people?
- **RQ4** How can evaluation remain independent when simulated foot traffic is also used to choose the robot's fallback location?
- **RQ5** How well do simulated results of robot behavior around people agree with real-world observations?

## Roadmap

```mermaid
flowchart TD
    A["1. robot-hazards<br/>Why move at all?"]
    B["2. robot-failures<br/>What can the robot still do?"]
    C["3. fallback-procedures<br/>What should it do?"]
    D["4. fallback-locations<br/>Where should it go?"]
    E["5. worker-movement<br/>How do workers move?"]
    F["6. fallback-evaluation<br/>Does it work?"]

    A --> B --> C --> D --> E --> F
    A --> D
    A --> F
    B --> D
    C --> F
    D --> F
```

| From | To | What carries forward | Questions it shapes |
|---|---|---|---|
| robot-hazards | robot-failures | Whether a stopped robot is a problem, which determines if failures that still allow movement are worth studying | RQ1, RQ3 |
| robot-hazards | fallback-locations | The hazards and obstructions a location must avoid | RQ1 |
| robot-hazards | fallback-evaluation | The harms and disruptions worth measuring | RQ1 |
| robot-failures | fallback-procedures | The failures to address and the abilities that remain | RQ1, RQ2 |
| robot-failures | fallback-procedures | Odometry error over distance, a possible basis for the travel limit | RQ3 |
| robot-failures | fallback-locations | The tasks and routes that determine where a failure can occur | RQ4 |
| fallback-procedures | fallback-locations | The travel limit and what the robot does on arrival | RQ1, RQ4 |
| fallback-procedures | fallback-evaluation | Existing procedures that can serve as baselines | RQ2 |
| fallback-locations | worker-movement | The chosen identification method, which sets what a movement model must represent | RQ2, RQ3 |
| fallback-locations | fallback-evaluation | Whether foot traffic simulation is used to choose locations | RQ4 |
| worker-movement | fallback-evaluation | The model, parameters, and validation limits for testing | RQ3, RQ5 |

**Decision points**

1. **After robot-hazards:** if the evidence does not show that a stopped robot is a meaningful hazard or disruption, revisit the reason for moving it.
2. **After fallback-procedures:** set the failure assumptions, travel limit, and behavior on arrival.
3. **After fallback-locations:** choose the identification method. worker-movement is still needed if pedestrian simulation is not chosen, because simulated workers are used for testing.
4. **After fallback-evaluation:** fix the metrics, baselines, and experimental design before running the simulation.
