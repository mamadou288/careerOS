import UIKit
import Capacitor

class ViewController: CAPBridgeViewController {

    override func viewDidLoad() {
        super.viewDidLoad()
        // Do any additional setup after loading the view.
    }

    override func capacitorDidLoad() {
        // Configure Capacitor bridge
        bridge?.registerPluginType(CAPHttpPlugin.self)
    }
}
