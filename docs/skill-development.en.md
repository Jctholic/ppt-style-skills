# From a motion reference to a reusable skill

[中文](skill-development.md) · [English overview](../README.en.md) · [Folding fan examples](../examples/fan/README.md)

Start with what the audience should notice. Describe the movement independently of the source artwork. Keep the implementation, example designs and third-party material in separate records.

## Development and review

1. **Identify the reference.** Record the creator, title, source link and the mechanism you studied. Distinguish a tutorial link from a development log or a permission record. Mark missing information explicitly.
2. **Describe the motion.** Identify the moving objects, fixed anchors, initial and final states, triggers, timing and layer order. Use frame analysis to measure relationships. Keep tutorial frames out of the release.
3. **Implement and test.** Specify the usable inputs, ranges, units, defaults and fallbacks. Document third-party dependencies. Test different inputs and invalid values.
4. **Design separate examples.** Choose a new subject, composition, copy, colors, assets and pacing. Review the overall result for distinctive elements from the source, including the choreography. Record human decisions, changes and versions separately from AI assistance.
5. **Verify playback.** Report structure checks, still images, simulated previews and actual playback separately. For a live test, record the application, version, controls used, observed result and any fix.
6. **Check the release.** Review the specific files, licenses, modifications, credits, intended markets and distribution channels. Review paid distribution of editable files separately from showing a presentation. Keep sensitive permission records out of the repository.

## Build a local technical package

Run these commands from the repository root with Python 3.9 or later.

```sh
python3 tools/skill_pack.py audit
python3 tools/skill_pack.py audit --json
python3 tools/skill_pack.py pack ppt-folding-fan-morph fan-toolkit.zip
```

The [example manifest](../ppt-folding-fan-morph/technical-package.json) lists the code, parameters, guides and tests to include. The packer adds that record and a file checksum list. Extract the archive in an empty directory and follow the [standalone instructions](../ppt-folding-fan-morph/references/parameters.en.md). The two color presets need no external artwork. The original demonstration deck and GIF previews stay outside the package.

A listed manifest means the file checks passed. The audit flags only explicit missing-reference markers. Neither result determines copyright ownership, originality or commercial permission. Keep the source, permitted uses and human contributions on record. No repository-wide license is granted by this workflow.

For market-specific review, consult the [Chinese Copyright Law](https://www.ncac.gov.cn/xxfb/flfg/flfg_532/202103/t20210309_50530.html), [US Copyright Act, section 102](https://www.copyright.gov/title17/92chap1.html#102) and the [US Copyright Office discussion of human contributions to AI-assisted work](https://www.copyright.gov/newsnet/2025/1060.html).
