package MultiThreadding.Wait;

public class Waiter extends Thread{
    
    Restraunt restraunt;

    public Waiter(Restraunt restraunt){
        this.restraunt = restraunt;
    }

    @Override
    public void run() {
        restraunt.order();
    }
}
