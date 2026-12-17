from examples.checkout import checkout

def test_total():
    assert checkout(500, 100)['total_paise'] == 0
    assert checkout(500, 100)['first_item_share'] == 0.0
