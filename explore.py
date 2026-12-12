from pathlib import Path
import pandas as pd

RAW = Path("data/raw")
for f in sorted(RAW.glob("*.csv")):
    df = pd.read_csv(f)
    print("=" * 70)
    print(f.name, df.shape)
    print("Cột có giá trị thiếu:")
    print(df.isna().sum()[df.isna().sum() > 0])
    print("Số dòng trùng hoàn toàn:", df.duplicated().sum())