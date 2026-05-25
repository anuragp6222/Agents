package MultiThreadding.Syncronization;

public class App {
    public static void main(String[] args) {
        BankAccount b = new BankAccount();
        ConsumerDemo c1 = new ConsumerDemo(b);
        ConsumerDemo c2 = new ConsumerDemo(b);

        //Both started accessing same bank account
        c1.start();
        c2.start();
    }
}
