"""Numerical invariants and reproducibility checks for FeedbackLab."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np
from FeedbackLab.core import check_support, crossfit_rewards, estimate, sample_size


class OPEContracts(unittest.TestCase):
    def setUp(self):
        self.log={'context':np.array([0,0,0,0]),'action':np.array([0,1,0,1]),
                  'reward':np.array([1.,0.,1.,0.]),'propensity':np.full(4,.5)}
        self.target=np.array([[.25,.75]]);self.behavior=np.array([[.5,.5]])
        self.q=np.array([[1.,0.]]*4)

    def test_exact_balanced_log_has_known_policy_value(self):
        result=estimate(self.log,self.target,self.q,self.behavior)
        for method in ('ips','snips','dr','dm'):
            self.assertAlmostEqual(result[method]['estimate'],.25)
        self.assertEqual(result['naive']['estimate'],.5)

    def test_target_equal_behavior_ips_equals_logged_mean(self):
        result=estimate(self.log,self.behavior,self.q,self.behavior)
        self.assertEqual(result['ips']['estimate'],.5)
        self.assertEqual(result['diagnostics']['ess'],4.)

    def test_zero_support_is_not_fixed_numerically(self):
        with self.assertRaisesRegex(ValueError,'not identifiable'):
            check_support(np.array([[1.,0.]]),self.target)

    def test_mismatched_logged_propensity_is_rejected(self):
        self.log['propensity'][0]=.25
        with self.assertRaisesRegex(ValueError,'differs'):
            estimate(self.log,self.target,self.q,self.behavior)

    def test_invalid_reward_and_probability(self):
        self.log['reward'][0]=float('nan')
        with self.assertRaises(ValueError):estimate(self.log,self.target,self.q)
        with self.assertRaises(ValueError):check_support(self.behavior,[[.25,.25]])

    def test_crossfit_prediction_does_not_use_own_outcome(self):
        before=crossfit_rewards(self.log,1,2,seed=7)
        self.log['reward'][0]=0.
        after=crossfit_rewards(self.log,1,2,seed=7)
        np.testing.assert_array_equal(before[0],after[0])

    def test_power_increases_as_effect_shrinks(self):
        self.assertGreater(sample_size(.1,.005),sample_size(.1,.01)*3)


class Reproduction(unittest.TestCase):
    def test_example_can_be_reestimated(self):
        with TemporaryDirectory() as tmp:
            output = Path(tmp)
            cli = [sys.executable, '-m', 'FeedbackLab.main']
            subprocess.run(cli + ['demo', '--output', tmp, '--n', '80', '--repeats', '3'],
                           check=True, stdout=subprocess.DEVNULL)
            metrics = json.loads((output / 'metrics.json').read_text())
            self.assertEqual(len(metrics['summary']), 27)
            html = (output / 'index.html').read_text()
            self.assertEqual(html.count('<details'), 3)
            self.assertIn(f"{metrics['known_target_value']:.6f}", html)
            estimates = output / 'computed.json'
            subprocess.run(cli + ['estimate', '--logs', output / 'example_logs.csv',
                                  '--environment', output / 'environment.json',
                                  '--output', estimates],
                           check=True, stdout=subprocess.DEVNULL)
            self.assertEqual(json.loads(estimates.read_text()), metrics['example'])
