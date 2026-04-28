from typing import Dict, List

from . import database_service, matcher, seed_generator


def run_simulated_scan(generate_seed: bool = True) -> Dict[str, object]:
    assets = database_service.list_asset_internal()
    posts = seed_generator.generate_seed_posts(assets) if generate_seed else seed_generator.load_posts()
    detections = []
    for post in posts:
        detections.extend(matcher.match_post_against_assets(post, assets))
    database_service.save_detections(detections)
    return {
        "posts_scanned": len(posts),
        "matches_found": len(detections),
        "unauthorized": len([d for d in detections if d["authorization_status"] == "Unauthorized"]),
        "suspicious": len([d for d in detections if d["authorization_status"] == "Suspicious"]),
        "detections": detections,
    }
