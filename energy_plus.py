from pyenergyplus.plugin import EnergyPlusPlugin
from rule_engine_cli import decide_actions  # import your rule logic

class RuleEnginePlugin(EnergyPlusPlugin):
    def __init__(self):
        super().__init__()
        self.initialized = False

    def on_begin_timestep_before_predictor(self, state) -> int:
        ex = self.api.exchange

        if not self.initialized:
            # get handles (once)
            self.zone = "ZONE ONE"
            self.h_temp = ex.get_variable_handle(state, "Zone Mean Air Temperature", self.zone)
            self.h_heat_sp = ex.get_actuator_handle(state, "Schedule:Constant", "Schedule Value", "HTG-SP-SCHEDULE")
            self.h_cool_sp = ex.get_actuator_handle(state, "Schedule:Constant", "Schedule Value", "CLG-SP-SCHEDULE")
            self.initialized = True

        # get current temp (°C from EnergyPlus)
        temp_c = ex.get_variable_value(state, self.h_temp)
        temp_f = temp_c * 9/5 + 32  # convert to °F for your existing rule function

        # run your rule engine
        action = decide_actions(temp_f)

        # convert back to °C for EnergyPlus
        heat_sp_c = (action.heating_sp_f - 32) * 5/9
        cool_sp_c = (action.cooling_sp_f - 32) * 5/9

        # send control actions to EnergyPlus
        ex.set_actuator_value(state, self.h_heat_sp, heat_sp_c)
        ex.set_actuator_value(state, self.h_cool_sp, cool_sp_c)

        self.api.runtime.issue_info(
            state,
            f"[RuleEnginePlugin] Temp={temp_f:.1f}°F → HSP={action.heating_sp_f:.1f}°F, CSP={action.cooling_sp_f:.1f}°F, Mode={action.mode}"
        )
        return 0
