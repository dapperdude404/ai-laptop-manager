import unittest
from battery_telemetry import normalize_battery_provider, battery_provider_snapshot

class BatteryTelemetryTests(unittest.TestCase):
    def test_supported_charge_no_inferred_watts(self):
        d=normalize_battery_provider({"batteries":[
            {"EstimatedChargeRemaining":76,"EstimatedRunTime":88,"BatteryStatus":2,
             "DesignCapacity":None,"FullChargeCapacity":None,"SerialNumber":"SECRET"}]})
        self.assertEqual(d["batteries"][0]["charge_percent"],76)
        self.assertIsNone(d["batteries"][0]["power_watts"])
        self.assertIsNone(d["batteries"][0]["charge_cycle_count"])
        self.assertFalse(d["capabilities"]["watts"])
        self.assertNotIn("SECRET",str(d))
    def test_battery_absent(self):
        d=normalize_battery_provider({"batteries":[]})
        self.assertEqual(d["batteries"],[])
        self.assertFalse(d["capabilities"]["charge_percent"])
    def test_single_object_and_unknown_sentinels(self):
        d=normalize_battery_provider({"batteries":{
            "EstimatedChargeRemaining":255,"EstimatedRunTime":4294967295,
            "DesignCapacity":-1,"FullChargeCapacity":0}})
        battery=d["batteries"][0]
        self.assertIsNone(battery["charge_percent"])
        self.assertIsNone(battery["estimated_minutes"])
        self.assertFalse(d["capabilities"]["capacity_raw"])
    def test_no_current_from_capacity(self):
        d=normalize_battery_provider({"batteries":[
            {"DesignCapacity":42000,"FullChargeCapacity":36000}]})
        self.assertTrue(d["capabilities"]["capacity_raw"])
        self.assertIsNone(d["batteries"][0]["current_amperes"])
        self.assertIsNone(d["batteries"][0]["power_watts"])
    def test_invalid_payload(self):
        with self.assertRaises(ValueError):
            normalize_battery_provider(["bad"])
    def test_platform_restriction(self):
        import os
        if os.name != "nt":
            with self.assertRaises(RuntimeError):
                battery_provider_snapshot()
