import asyncio
import time

import pytest

from src.aggregator import AsyncAggregator
from src.clients.mock_client import MockClient


@pytest.mark.asyncio
async def test_successful_results_are_retained_when_one_provider_fails():
    failing_client = MockClient(name="Failing Client", delay=0.05, should_fail=True)
    successful_client = MockClient(name="Successful Client", delay=0.05)
    aggregator = AsyncAggregator(clients=[failing_client, successful_client], timeout=1)

    results = await aggregator.aggregate("test prompt")

    assert len(results) == 2
    assert results[0].provider == "Failing Client"
    assert results[0].success is False
    assert "simulated permanent failure" in results[0].error
    assert results[1].provider == "Successful Client"
    assert results[1].success is True
    assert results[1].error is None
    assert results[1].response is not None


@pytest.mark.asyncio
async def test_slow_provider_times_out_but_fast_provider_succeeds():
    slow_client = MockClient(name="Slow Client", delay=1.0)
    fast_client = MockClient(name="Fast Client", delay=0.05)
    aggregator = AsyncAggregator(clients=[slow_client, fast_client], timeout=0.1)

    results = await aggregator.aggregate("test prompt")

    slow_result, fast_result = results
    assert slow_result.provider == "Slow Client"
    assert slow_result.success is False
    assert "timed out" in slow_result.error
    assert fast_result.provider == "Fast Client"
    assert fast_result.success is True


@pytest.mark.asyncio
async def test_aggregator_does_not_wait_for_full_slow_client_delay():
    slow_client = MockClient(name="Slow Client", delay=2.0)
    aggregator = AsyncAggregator(clients=[slow_client], timeout=0.1)
    start = time.perf_counter()

    results = await aggregator.aggregate("test prompt")

    elapsed = time.perf_counter() - start
    assert results[0].success is False
    assert "timed out" in results[0].error
    assert elapsed < 0.5


@pytest.mark.asyncio
async def test_failure_information_identifies_provider_and_reason():
    client = MockClient(name="Broken Provider", delay=0.01, should_fail=True)
    aggregator = AsyncAggregator(clients=[client], timeout=1)

    results = await aggregator.aggregate("test prompt")

    result = results[0]
    assert result.provider == "Broken Provider"
    assert result.success is False
    assert result.error == "Broken Provider simulated permanent failure"


@pytest.mark.asyncio
async def test_asyncio_timeout_raises_timeout_error():
    async def slow_operation():
        await asyncio.sleep(1)

    with pytest.raises(TimeoutError):
        async with asyncio.timeout(0.05):
            await slow_operation()


@pytest.mark.asyncio
async def test_aggregator_does_not_accumulate_results_between_calls():
    client = MockClient(name="Client", delay=0.01)
    aggregator = AsyncAggregator(clients=[client], timeout=1)

    first_results = await aggregator.aggregate("first prompt")
    second_results = await aggregator.aggregate("second prompt")

    assert len(first_results) == 1
    assert len(second_results) == 1
    assert first_results is not second_results


@pytest.mark.asyncio
async def test_clients_run_concurrently():
    clients = [MockClient(name=f"Client {i}", delay=0.25) for i in range(1, 4)]
    aggregator = AsyncAggregator(clients=clients, timeout=1, max_attempts=1)
    start = time.perf_counter()

    results = await aggregator.aggregate("test prompt")

    elapsed = time.perf_counter() - start
    assert all(result.success for result in results)
    assert elapsed < 0.6


@pytest.mark.asyncio
@pytest.mark.parametrize("concurrent", [False, True], ids=["sequential", "concurrent"])
async def test_retry_state_is_independent_between_requests(concurrent):
    # Both operations need three attempts to succeed, but only get two.
    # A shared retry counter could incorrectly let a later operation succeed.
    client = MockClient(name="Retry Client", delay=0.01, failures_before_success=2)
    aggregator = AsyncAggregator(
        clients=[client], timeout=1, max_attempts=2, base_delay=0
    )

    if concurrent:
        first, second = await asyncio.gather(
            aggregator.aggregate("First prompt"), aggregator.aggregate("Second prompt")
        )
    else:
        first = await aggregator.aggregate("First prompt")
        second = await aggregator.aggregate("Second prompt")

    assert len(first) == len(second) == 1
    assert first[0].success is False
    assert second[0].success is False
    assert "temporary failure" in first[0].error
    assert "temporary failure" in second[0].error
    assert client.attempt_count == 4
