import pytest
from test_research_v2 import v2  # noqa: F401


@pytest.mark.parametrize('v2', ['concept-v1'], indirect=True)
def test_compare_is_gone_even_with_a_valid_pair_and_old_etag(v2):
    client, data = v2
    response = client.get('/api/v2/compare', params={
        'release_id': data['release'], 'company_ids': ','.join(data['keys'][:2])
    }, headers={'If-None-Match': 'W/"former-comparison"'})
    assert response.status_code == 404
    assert response.headers['cache-control'] == 'no-store' and 'etag' not in response.headers
