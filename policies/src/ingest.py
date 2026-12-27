import sqlite3
from ucimlrepo import fetch_ucirepo

# 1. Download the data
ds = fetch_ucirepo(id=350)
raw = ds.data.features.copy()
raw["default"] = ds.data.targets.iloc[:, 0]

# 2. Store the raw data
con = sqlite3.connect("/data/credit.db")
raw.to_sql("raw", con, if_exists="replace", index=False)

# 3. Clean: keep credit behaviour, drop personal attributes
keep = ["X1"] + [f"X{i}" for i in range(6, 24)] + ["default"]
clean = raw[keep].dropna().drop_duplicates()
clean.columns = (["limit_bal"]
                 + [f"status_{i}" for i in range(1, 7)]
                 + [f"bill_{i}" for i in range(1, 7)]
                 + [f"paid_{i}" for i in range(1, 7)]
                 + ["default"])

# 4. Check and save
assert len(clean) > 25000 and set(clean["default"]) == {0, 1}
clean.to_sql("clean", con, if_exists="replace", index=False)
print("rows:", len(clean))
