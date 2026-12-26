import unittest
import numpy as np
from main import modulate_ook, coherent_demodulate, theoretical_ook_ber, SAMPLES_PER_BIT

class OOKTests(unittest.TestCase):
    def test_noiseless_roundtrip(self):
        bits = np.array([0, 1, 1, 0, 1], dtype=np.uint8)
        signal, carrier = modulate_ook(bits)
        self.assertEqual(len(signal), len(bits) * SAMPLES_PER_BIT)
        np.testing.assert_array_equal(signal[:SAMPLES_PER_BIT], 0)
        np.testing.assert_allclose(signal[SAMPLES_PER_BIT:2*SAMPLES_PER_BIT], carrier[SAMPLES_PER_BIT:2*SAMPLES_PER_BIT])
        recovered, stats, threshold = coherent_demodulate(signal, len(bits))
        np.testing.assert_array_equal(recovered, bits)
        self.assertGreater(threshold, 0)

    def test_theoretical_ber(self):
        values = theoretical_ook_ber(np.array([-4, 0, 4, 12]))
        self.assertTrue(np.all(np.diff(values) < 0))
        self.assertAlmostEqual(values[1], 0.1586552539, places=8)

if __name__ == '__main__':
    unittest.main()
