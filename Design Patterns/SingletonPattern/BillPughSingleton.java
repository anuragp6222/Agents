package SingletonPattern;

public class BillPughSingleton {
    
    /*
    class Singleton {

    private Singleton() {}

    private static class Helper {
        private static final Singleton INSTANCE = new Singleton();
    }

    public static Singleton getInstance() {
        return Helper.INSTANCE;
    }
}
    */

private final String instanceId;

private BillPughSingleton(){
    this.instanceId="Instance-"+System.nanoTime();
    System.out.println("BillPaughSingleton Created with ID:"+ instanceId) ;
}

/*
     * Static inner helper class
     * This class is loaded only when getInstance() is called
 */
private static class SingletonHelper{
// Static initializer - runs when class is loaded

private static final BillPughSingleton INSTANCE = new BillPughSingleton();
}

private static BillPughSingleton getInstance(){
    return SingletonHelper.INSTANCE;
}

private String getInstanceId() {
    return instanceId;
}
}
