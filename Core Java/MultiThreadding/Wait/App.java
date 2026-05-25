package MultiThreadding.Wait;

public class App {
    public static void main(String[] args) {
        Restraunt r = new Restraunt();
        Waiter w = new Waiter(r);
        Chef c = new Chef(r);
        w.start();
        c.start();
    }
}
