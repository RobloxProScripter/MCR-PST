# Uso (no Termux, na raiz do repo): python apply.py
import sys, shutil, os
here = os.path.dirname(os.path.abspath(__file__))
base = "android/app/src/main/java/com/metallic/chiaki/session/"
shutil.copy(os.path.join(here, "AutoClicker.kt"), base + "AutoClicker.kt")
p = base + "StreamInput.kt"
s = open(p).read()
if "autoClicker" in s: sys.exit("ja aplicado")

s = s.replace("""	var controllerStateChangedCallback: ((ControllerState) -> Unit)? = null
""", """	var controllerStateChangedCallback: ((ControllerState) -> Unit)? = null

	// MCR. PST
	val autoClicker = AutoClicker { controllerStateUpdated() }
	private var autoClickerComboLatch = false
""", 1)

s = s.replace("""		return controllerState or touchControllerState
	}""", """		val result = controllerState or touchControllerState
		result.buttons = result.buttons or autoClicker.mask
		return result
	}""", 1)

s = s.replace("""		val keyCode = event.keyCode
		val action = event.action == KeyEvent.ACTION_DOWN
""", """		val keyCode = event.keyCode
		val action = event.action == KeyEvent.ACTION_DOWN

		// MCR. PST: Volume+ liga/desliga o auto-clicker (funciona só com a tela)
		if(keyCode == KeyEvent.KEYCODE_VOLUME_UP)
		{
			if(action && event.repeatCount == 0) autoClicker.toggle()
			return true
		}
""", 1)

s = s.replace("""		controllerStateUpdated()
		return true
	}

	fun onGenericMotionEvent""", """		// MCR. PST: L3+R3 juntos liga/desliga o auto-clicker (controle físico)
		val both = ControllerState.BUTTON_L3 or ControllerState.BUTTON_R3
		val comboDown = keyControllerState.buttons and both == both
		if(comboDown && !autoClickerComboLatch) autoClicker.toggle()
		autoClickerComboLatch = comboDown

		controllerStateUpdated()
		return true
	}

	fun onGenericMotionEvent""", 1)
open(p, "w").write(s)
print("ok")
