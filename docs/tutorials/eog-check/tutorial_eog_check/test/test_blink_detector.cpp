#include <cmath>
#include <vector>

#include "gtest/gtest.h"

#include "tutorial_eog_check/BlinkDetector.h"

using tutorial::BlinkDetector;

namespace {

constexpr double kRate = 512.0;
constexpr double kDuration = 1.5;

// A Gaussian blink of the given amplitude centred at `center_s`, sampled for `duration_s`.
std::vector<double> signal_with_blinks(const std::vector<double>& centers_s, double amplitude, double duration_s) {
    std::vector<double> x;
    for (std::size_t n = 0; n < static_cast<std::size_t>(duration_s * kRate); ++n) {
        const double t = static_cast<double>(n) / kRate;
        double value = 0.0;
        for (const double center : centers_s) {
            value += amplitude * std::exp(-0.5 * std::pow((t - center) / 0.07, 2.0));
        }
        x.push_back(value);
    }
    return x;
}

struct Result {
    int starts = 0;
    int ends = 0;
    std::vector<std::size_t> start_samples;
    std::vector<std::size_t> end_samples;
};

Result run(BlinkDetector& detector, const std::vector<double>& signal) {
    Result result;
    for (std::size_t n = 0; n < signal.size(); ++n) {
        const auto event = detector.process(signal[n]);
        if (event == BlinkDetector::Event::Start) {
            ++result.starts;
            result.start_samples.push_back(n);
        } else if (event == BlinkDetector::Event::End) {
            ++result.ends;
            result.end_samples.push_back(n);
        }
    }
    return result;
}

}  // namespace

TEST(BlinkDetectorTest, OneBlinkGivesOneStartAndOneEnd) {
    BlinkDetector detector(kRate, 80.0, kDuration);
    const auto result = run(detector, signal_with_blinks({1.0}, 150.0, 4.0));

    EXPECT_EQ(result.starts, 1);
    EXPECT_EQ(result.ends, 1);
    EXPECT_FALSE(detector.active());
}

TEST(BlinkDetectorTest, ABlinkLastsExactlyTheDuration) {
    BlinkDetector detector(kRate, 80.0, kDuration);
    const auto result = run(detector, signal_with_blinks({1.0}, 150.0, 4.0));

    ASSERT_EQ(result.starts, 1);
    ASSERT_EQ(result.ends, 1);
    // the end is 1.5 s of samples after the start, not when the waveform goes down
    EXPECT_EQ(result.end_samples[0] - result.start_samples[0], static_cast<std::size_t>(std::llround(kDuration * kRate)));
}

TEST(BlinkDetectorTest, TheDurationCanBeChanged) {
    BlinkDetector detector(kRate, 80.0, 0.5);
    const auto result = run(detector, signal_with_blinks({1.0}, 150.0, 4.0));

    ASSERT_EQ(result.ends, 1);
    EXPECT_EQ(result.end_samples[0] - result.start_samples[0], static_cast<std::size_t>(std::llround(0.5 * kRate)));
}

TEST(BlinkDetectorTest, ABlinkInsideTheDurationIsIgnored) {
    BlinkDetector detector(kRate, 80.0, kDuration);
    // a second blink 0.6 s after the first, well inside its 1.5 s: still the old blink, no new event
    const auto result = run(detector, signal_with_blinks({1.0, 1.6}, 150.0, 4.0));

    EXPECT_EQ(result.starts, 1);
    EXPECT_EQ(result.ends, 1);
}

TEST(BlinkDetectorTest, ABlinkAfterTheEndIsANewBlink) {
    BlinkDetector detector(kRate, 80.0, kDuration);
    // the second one comes 2.5 s after the first: the first ended at 2.5 s - 0.07 ..., so it is a new blink
    const auto result = run(detector, signal_with_blinks({1.0, 3.5}, 150.0, 6.0));

    EXPECT_EQ(result.starts, 2);
    EXPECT_EQ(result.ends, 2);
}

TEST(BlinkDetectorTest, ASmallDeflectionIsNotABlink) {
    BlinkDetector detector(kRate, 80.0, kDuration);
    const auto result = run(detector, signal_with_blinks({1.0}, 40.0, 4.0));

    EXPECT_EQ(result.starts, 0);
    EXPECT_EQ(result.ends, 0);
}

TEST(BlinkDetectorTest, ANegativeBlinkIsDetectedToo) {
    BlinkDetector detector(kRate, 80.0, kDuration);
    const auto result = run(detector, signal_with_blinks({1.0}, -150.0, 4.0));

    EXPECT_EQ(result.starts, 1);
    EXPECT_EQ(result.ends, 1);
}

TEST(BlinkDetectorTest, AStreamThatStopsInsideABlinkLeavesItOpen) {
    BlinkDetector detector(kRate, 80.0, kDuration);
    // 1.2 s of data: the blink started at 1 s and has not ended: no End yet
    const auto result = run(detector, signal_with_blinks({1.0}, 150.0, 1.2));

    EXPECT_EQ(result.starts, 1);
    EXPECT_EQ(result.ends, 0);
    EXPECT_TRUE(detector.active());
}
