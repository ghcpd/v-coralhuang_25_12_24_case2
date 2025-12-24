import concurrent.futures
from user_display_optimized import filter_users


def test_concurrent_filters(sample_users):
    # Run multiple filter calls in parallel and ensure deterministic and no crashes
    def run():
        return filter_users(sample_users, {"name": "User1"}, workers=4)

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        futures = [ex.submit(run) for _ in range(8)]
        results = [f.result() for f in futures]
    # All results should be lists and identical lengths
    lengths = [len(r) for r in results]
    assert all(l == lengths[0] for l in lengths)
