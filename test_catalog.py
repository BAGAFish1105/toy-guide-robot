import csv
from pathlib import Path

catalog_path = Path("data/mock_toy_catalog.csv")

if not catalog_path.exists():
    print("没有找到玩具清单文件：", catalog_path)
else:
    print("成功找到玩具清单：", catalog_path)

    with catalog_path.open("r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        toys = list(reader)

    print("玩具数量：", len(toys))
    print("字段名称：", reader.fieldnames)

    print("\n前 3 个玩具：")
    for toy in toys[:3]:
        print("ID：", toy["product_id"])
        print("名称：", toy["toy_name"])
        print("分类：", toy["category"])
        print("适合年龄：", toy["age_min"], "-", toy["age_max"], "岁")
        print("价格范围：", toy["price_min"], "-", toy["price_max"], "元")
        print("-" * 30)