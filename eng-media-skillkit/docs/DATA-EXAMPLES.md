# 工程实验与数据处理 · Engineering data examples

[中文安装说明](../README.md) · [English setup](../README.en.md) · [技能清单 / Skills](SKILLS.md)

安装技能只需要 Python 3.10 或更高版本。下面的计算示例还用到了科学计算库。若要复现全部示例，可在独立的 Python 3.13 虚拟环境安装[测试依赖](../tools/requirements-data.txt)。首次获取这些依赖需要网络或本地安装包。以下命令都从解压后的技能包根目录运行。

The offline installer uses only Python 3.10 or newer. The calculations below use optional scientific packages. To run every example, use a separate Python 3.13 virtual environment and the [tested dependencies](../tools/requirements-data.txt). Getting these packages requires network access or local wheels. Run the commands from the extracted kit folder.

```sh
python -m pip install --only-binary=:all: -r tools/requirements-data.txt
```

## 温度和不确定度 · Temperature and uncertainty

```sh
python -B skills/uncertainty-and-units/scripts/convert_units.py --value 25 --unit degC --to degF --uncertainty 0.2
```

25 °C 对应 77 °F。0.2 °C 的标准不确定度是温差，只乘以 1.8，得到 0.36 °F。

The reading converts to 77 °F. Standard uncertainty describes a difference, so only the scale factor applies. Expect 0.36 °F.

## 六组试验 · A six-run experiment

```sh
python -B -c "import sys; sys.path.insert(0, 'skills/experimental-design/scripts'); from doe_designs import full_factorial; print(full_factorial({'layer_mm': [0.1, 0.2, 0.3], 'speed_mm_s': [30, 60]}, seed=14))"
```

三档层高和两档速度组成六种组合。每种只出现一次。若要估计样件间的变异，请另行安排独立重复。这里的数值仅用于生成试验表。

Three layer heights and two speeds give six distinct settings, each used once. Plan independent replicates to estimate specimen-to-specimen variability. These values illustrate the design table only.

## 标定数据 · Calibration readings

```sh
python -B skills/statistical-analysis/scripts/assumption_checks.py --csv docs/examples/calibration.csv --value voltage_mV
```

[模拟标定数据](examples/calibration.csv)共 11 行，电压列没有缺失值。预期输出包含 `N=11 N_missing=0`。这一步只演示读表和检查缺失值。要检查标定线的误差分布，应在拟合之后检查残差。

The [simulated calibration data](examples/calibration.csv) contain 11 readings with no missing voltages. Expect `N=11 N_missing=0`. This illustrates input and missing-value checks. For a fitted calibration line, assess the residuals when checking the error distribution.

## 回归测试 · Regression tests

```sh
python -m unittest discover -s tests -p test_data_examples.py -v
```

测试还会核对两组独立样本的样本量计算、中文 CSV 组名、Markdown 原文和代码块保护。检查输出中是否出现 `skipped`，缺少依赖时相应测试会跳过。

The tests also exercise sample size calculation for two independent groups, Chinese CSV labels and Markdown source and code block preservation. A `skipped` line identifies a test missing optional dependencies.
