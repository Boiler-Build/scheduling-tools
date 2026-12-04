public class ClassTimes {
    private double [] times;
    private String [] dates;

    public ClassTimes(double [] times, String[] dates) {
        if (times == null || dates == null || times.length != dates.length) {
            throw new IllegalArgumentException("Dates and times must be non-null arrays of equal length");
        }
        this.dates = dates.clone();
        this.times = times.clone();
    }
    public String getDates(int idx) {
        return dates[idx];
    }
    public double getTime(int idx) {
        return times[idx];
    }

    public int getOptionCount() {
        return times.length;
    }
}
