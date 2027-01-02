# Roadmap

## Milestone 0: end-to-end system on a small rover
- [x] Project skeleton with a simulated chassis
- [x] Simulated arm with web controls and safety rules
- [ ] Fix the known safety gaps in the simulated rover (before any hardware driver)
- [ ] Build [prototype v1](https://github.com/weiboz0/crawlrover/blob/main/docs/designs/001-prototype-v1.md): two-joint camera lift, two cameras, network cable
- [ ] Waveshare chassis driver
- [ ] Live video over WebRTC
- [ ] Footage storage and key-frame extraction
- [ ] Out-of-the-box model inference, measuring latency, CPU/GPU use and concurrency

## Milestone 1: full-size rover
- [ ] Overlander-T chassis driver
- [ ] Arm built and load tested ([build guide](arm-build-guide.md)), with the Maestro servo driver
- [ ] Sixth arm axis (forearm roll)
- [ ] Priority extras: tilt warning, battery warning, humidity sensor ([list](extras.md))
- [ ] Separate navigation cameras and LED lighting
- [ ] Tests of speed, stability under load, battery life, control range and lighting

## Milestone 2: AI-assisted inspection
- [ ] Human-labeled dataset with separate training, validation and test sets
- [ ] Fine-tuned models compared with out-of-the-box models
- [ ] Offline evaluation (ROC AUC, precision, recall)
- [ ] Real-environment evaluation (precision, recall)
