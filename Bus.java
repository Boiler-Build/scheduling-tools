/**
 * Hard-coded bus times
 * Under the assumption that the shuttle times never change
 * Bus
 */
public class Bus {
    private boolean wl = false;
    private double[] times = new double[8];

    // Bus constructor, specify if its a westlaf bus or an indy bus
    public Bus(boolean iswl) {
        if (iswl) {
            this.wl = true;
            double [] addedtimes = {6.25, 8.45, 10.45, 12.45, 14.45, 17.00, 19.00, 22.00};
            this.times = addedtimes;
        } else {
            this.wl = false;
            double [] addedtimes = {6.55, 8.55, 10.55, 12.55, 14.55, 17.00, 19.00, 22.00};
            this.times = addedtimes;
        }
    }
    // get time, used index because this will be "recursed" through later to check if time works, basically
    public double getTime(int index) {
        return times[index];
    }
    // Check which way the bus is going
    public boolean isWL() {
        return wl;
    }
}
