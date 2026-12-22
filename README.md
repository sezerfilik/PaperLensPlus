# PaperLens Plus
 
**[Download the complete offline app](https://github.com/sezerfilik/PaperLensPlus/releases/latest)**

The GitHub source tree contains the code, trained models and evaluation data. Extract the release ZIP for the standalone dashboard. To run this tree, copy PaperLensPlus.html from the release into this directory.


Open PaperLensPlus.html. See BASLA.txt for Turkish documentation. The source template index.html needs build.py. The offline artifact embeds data and model. No training or installation is needed for offline use.

## Reproduce the frozen benchmark

Run in a fresh extracted copy. Use Python 3.12 and Node 24. No private credentials are needed. Training writes new model and audit files. The included Python server and model build are optional.

    python -m pip install -r requirements.txt scikit-learn==1.8.0
    python unpack.py
    python train.py
    node benchmark.js
    python report.py
    python build.py
    node smoke.js
    node test.js
    python -m unittest

The frozen Max baseline is max.js and max_methods.js. The two test sets are scored in benchmark.js using only title and abstract. That step compares every Plus test result with the Python implementation including scores within 0.00001. report.py compares the two models on the same PMIDs using a two-sided exact McNemar test. smoke.js uses Node and a minimal DOM simulation. Its snapshot assertions refer to the supplied release.

## Refresh the sample

After unpack.py, run python collect.py and python prepare.py before training to repeat the live queries. The index and rankings change over time. For exact reproduction, omit refresh. The original archive is retained by unpack.py in data/max.json. Only filtered records are embedded. Identifiers and exclusion reasons are in excluded.csv.

Europe PMC REST API https://www.ebi.ac.uk/europepmc/webservices/rest/search
Optional Scholar provider https://github.com/zaytoun/scihub.py (MIT in vendor_LICENSE.txt).
The original user-supplied Markdown file is retained in Belgeler. It is not sent to the analysis service.
