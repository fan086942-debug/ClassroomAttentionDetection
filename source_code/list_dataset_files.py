from huggingface_hub import list_repo_tree


def main():
    items = list_repo_tree(
        "wintonYF/SCB-Dataset",
        repo_type="dataset",
        recursive=True,
        expand=True,
    )
    for item in items:
        path = item.path
        if path.lower().endswith((".zip", ".yaml", ".yml")):
            size = getattr(item, "size", None)
            print(f"{path}\t{size}")


if __name__ == "__main__":
    main()
