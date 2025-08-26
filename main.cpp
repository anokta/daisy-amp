#include <algorithm>
#include <cmath>

#include "daisy_pod.h"

constexpr int kSampleRate = 48000;
constexpr int kChannelCount = 2;
constexpr int kFrameCount = 16;

constexpr float kMaxGainDb = 48.0f;

static daisy::DaisyPod hw;  // target the Daisy Pod hardware.

static void AudioCallback(daisy::AudioHandle::InputBuffer in, daisy::AudioHandle::OutputBuffer out,
                          size_t size) noexcept {
  hw.ProcessAllControls();
  const float gain = std::pow(10.0f, 0.05f * hw.knob1.Value() * kMaxGainDb);
  for (int i = 0; i < kChannelCount; ++i) {
    for (int frame = 0; frame < kFrameCount; ++frame) {
      out[i][frame] = std::clamp(gain * in[i][frame], -1.0f, 1.0f);
    }
  }
}

int main(void) {
  hw.Init();
  hw.SetAudioSampleRate(daisy::SaiHandle::Config::SampleRate::SAI_48KHZ);
  hw.SetAudioBlockSize(kFrameCount);
  hw.StartAdc();
  hw.StartAudio(AudioCallback);
}
