# Future Enhancements

These are proposed, not implemented.

## Detection

- Dedicated two-wheeler (rider) detection.
- Pedestrian detection and counting.
- Vehicle tracking across frames, to count distinct vehicles rather than visible ones.
- Custom-trained model on local traffic footage.

## Signal control

- Yellow (amber) phase with safety interlocks.
- Protected pedestrian crossing phases.
- Emergency vehicle prioritization.
- Full signal sequencing and conflict checking.

## Coverage

- Multi-lane monitoring and multiple camera inputs.
- Multi-intersection coordination.

## Deployment and validation

- Hardware-based deployment in a controlled environment.
- Real-world testing and measurement, including detection accuracy and timing performance.
- Safety assessment against applicable traffic-signal standards.

## Known limitations of the current prototype

- Per-frame counting with median smoothing; no tracking.
- Generic COCO model; accuracy on local traffic is unknown.
- Fixed phase timing and no yellow phase.
- Runs on one laptop and one Arduino; single intersection.
- Not validated on physical hardware in this repository and not tested on real roads.
