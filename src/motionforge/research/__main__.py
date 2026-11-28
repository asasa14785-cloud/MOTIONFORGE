from .github import search_repositories
from .huggingface import search_hub
from .assets import search_openverse, search_polyhaven
from .patents import build_google_patents_search
from .papers import search_arxiv
import argparse, json


def main():
    p = argparse.ArgumentParser(prog="motionforge-research")
    sub = p.add_subparsers(dest="source", required=True)
    g = sub.add_parser("github"); g.add_argument("query"); g.add_argument("--limit", type=int, default=12)
    h = sub.add_parser("hf"); h.add_argument("query"); h.add_argument("--kind", choices=["models", "datasets", "spaces"], default="models"); h.add_argument("--limit", type=int, default=12)
    a = sub.add_parser("assets"); a.add_argument("query"); a.add_argument("--provider", choices=["openverse-images", "openverse-audio", "polyhaven"], default="openverse-images"); a.add_argument("--limit", type=int, default=12)
    pt = sub.add_parser("patents"); pt.add_argument("query", nargs="?", default=""); pt.add_argument("--topic", choices=list(__import__('motionforge.research.patents', fromlist=['TOPICS']).TOPICS), default=None)
    ar = sub.add_parser("arxiv"); ar.add_argument("query"); ar.add_argument("--limit", type=int, default=10)
    args = p.parse_args()
    if args.source == "github": result = search_repositories(args.query, args.limit)
    elif args.source == "hf": result = search_hub(args.query, args.kind, args.limit)
    elif args.source == "assets":
        if args.provider == "polyhaven": result = search_polyhaven(args.query, args.limit)
        else: result = search_openverse(args.query, "audio" if args.provider.endswith("audio") else "images", args.limit)
    elif args.source == "patents": result = build_google_patents_search(args.query, args.topic)
    else: result = search_arxiv(args.query, args.limit)
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__": main()
