#ifndef TUTORIAL_EOG_CHECK_BLINK_DETECTOR_H
#define TUTORIAL_EOG_CHECK_BLINK_DETECTOR_H

#include <algorithm>
#include <cmath>
#include <cstddef>

namespace tutorial {

// Detects eye blinks in a single, already filtered signal, sample by sample.
//
// A blink is a large deflection that is strongest on the frontal channels (Fp1, Fp2) and has the same
// polarity on both. The detector works on ONE signal, normally the mean of Fp1 and Fp2 after a band-pass
// of 1-10 Hz (the filter chain that runs before the node: the detector does no filtering of its own).
//
//   1. a blink STARTS when the absolute value of the signal reaches `threshold`;
//   2. a blink lasts `duration_s` (1.5 s by default in the node): it ENDS exactly that long after it
//      started, whatever the signal does in between;
//   3. while a blink is open every other crossing of the threshold is part of it: no new event.
//
// Rule 2 and 3 are the whole point of the class: a blink is one event of a fixed length, so a double
// blink, or the ripples of the waveform, give one Start and one End, not several.
class BlinkDetector {
  public:
    enum class Event { None, Start, End };

// --8<-- [start:constructor]
    BlinkDetector(double samplerate, double threshold, double duration_s)
        : threshold_(threshold),
          duration_samples_(std::max<std::size_t>(1, static_cast<std::size_t>(std::llround(duration_s * samplerate)))) {}
// --8<-- [end:constructor]

    bool active(void) const { return this->active_; }

// --8<-- [start:process]
    // Feeds one sample, returns the event it produced, if any.
    Event process(double value) {
        if (this->active_) {
            // blink open: count samples, ignore the signal
            if (++this->elapsed_ >= this->duration_samples_) {
                this->active_ = false;
                return Event::End;
            }
            return Event::None;
        }
        if (std::fabs(value) >= this->threshold_) {
            this->active_ = true;
            this->elapsed_ = 0;
            return Event::Start;
        }
        return Event::None;
    }
// --8<-- [end:process]

  private:
    double threshold_;
    std::size_t duration_samples_;

    bool active_ = false;
    std::size_t elapsed_ = 0;
};

}  // namespace tutorial

#endif  // TUTORIAL_EOG_CHECK_BLINK_DETECTOR_H
