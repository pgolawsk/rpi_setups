# HAL, 20261217, ask before rebooting the controller; pause module cannot do "timeout + typed answer"
"""Return choice = night (default) | now | skip. Never blocks without a TTY."""
import time

from ansible.errors import AnsiblePromptInterrupt, AnsiblePromptNoninteractive
from ansible.plugins.action import ActionBase
from ansible.utils.display import Display

display = Display()


class ActionModule(ActionBase):
    BYPASS_HOST_LOOP = True

    def run(self, tmp=None, task_vars=None):
        result = super().run(tmp, task_vars)
        prompt = self._task.args["prompt"]
        seconds = int(self._task.args.get("seconds", 120))
        answer = ""
        start = time.time()
        try:
            typed = display.prompt_until(prompt, seconds=seconds)
            # text without Enter when the time runs out is not an answer
            if time.time() - start < seconds:
                answer = typed.decode(errors="replace").strip().lower()
        except AnsiblePromptNoninteractive:
            display.display(prompt)
            display.display("No terminal - using the default.")
        except AnsiblePromptInterrupt:
            answer = "skip"
        # only the full word "now" reboots at once, anything unknown is the safe default
        choice = {"now": "now", "s": "skip", "skip": "skip"}.get(answer, "night")
        result.update(changed=False, choice=choice)
        return result
