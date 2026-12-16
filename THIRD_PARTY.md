# Third-party components

Setup installs the speech runtime into `.venv` and fetches voice packs into `.cache/voices`.
You need Windows x64, the .NET Framework compiler and uv. Setup uses Python 3.12 with Tk. If needed, uv can download Python. The gallery and sample audio are generated locally.

## What setup downloads

| Component | Origin and licensing evidence |
|---|---|
| Speech runtime | [sherpa-onnx 1.13.8](https://pypi.org/project/sherpa-onnx/1.13.8/) and [sherpa-onnx-core 1.13.8](https://pypi.org/project/sherpa-onnx-core/1.13.8/) from PyPI. The [sherpa-onnx project license](https://github.com/k2-fsa/sherpa-onnx/blob/v1.13.8/LICENSE) is Apache-2.0. |
| Speech tempo | [PyAV 19.0.2](https://pypi.org/project/av/19.0.2/) supplies FFmpeg’s [atempo filter](https://ffmpeg.org/ffmpeg-filters.html#atempo) in the Windows wheel. PyAV uses BSD-3-Clause. The inspected FFmpeg 9.0.2 filter library reports LGPL version 3 or later. See [FFmpeg licensing](https://ffmpeg.org/legal.html) before redistributing binaries. |
| KittenTTS Nano 0.8 FP32 | [KittenML model card](https://huggingface.co/KittenML/kitten-tts-nano-0.8-fp32) lists Apache-2.0. The reader uses the [sherpa-onnx conversion](https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/kitten-nano-en-v0_8-fp32.tar.bz2). |
| Kokoro 82M v1.0 FP32 | [hexgrad model card](https://huggingface.co/hexgrad/Kokoro-82M) lists Apache-2.0. The reader uses the [sherpa-onnx conversion](https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/kokoro-multi-lang-v1_0.tar.bz2). |

[uv.lock](uv.lock) pins Windows x64 wheel hashes. [Voice setup](speech/setup.py)
checks archive sizes and SHA-256 digests against values pinned in the reader.
Compare those values with the [upstream release metadata](https://api.github.com/repos/k2-fsa/sherpa-onnx/releases/tags/tts-models)
when updating either pack.

## Native code and pronunciation data

- The Windows core wheel inspected here contains ONNX Runtime 1.28.2.
  See Microsoft's [MIT license](https://github.com/microsoft/onnxruntime/blob/v1.28.2/LICENSE)
  and [third-party notices](https://github.com/microsoft/onnxruntime/blob/v1.28.2/ThirdPartyNotices.txt).
- Both packs include `espeak-ng-data`. The sherpa-onnx 1.13.8 build references
  [eSpeak NG](https://github.com/k2-fsa/sherpa-onnx/blob/v1.13.8/cmake/espeak-ng-for-piper.cmake)
  and [Piper phonemization](https://github.com/k2-fsa/sherpa-onnx/blob/v1.13.8/cmake/piper-phonemize.cmake).
  The pinned eSpeak NG fork identifies [GPL version 3 or later and component-specific terms](https://github.com/csukuangfj/espeak-ng/blob/ed530aa113046142eb5115cf2fc9157854d0ffe1/README.md#license-information).
  The pinned Piper phonemization fork carries an [MIT license](https://github.com/csukuangfj/piper-phonemize/blob/f3ff95afc03640bc1399e113e83361192a2fafb4/LICENSE.md).

## Before redistributing files

Keep the virtual environment, caches, builds and generated recordings out of
a source-only copy. Before sharing an installer, binary or model archive,
check the terms for each library, dictionary, voice table and data file.
Check how the native libraries were built and which notices, license texts
and source files you need to provide. Review generated audio separately
before sharing it.

The reader’s MIT license covers its original code and documentation.
