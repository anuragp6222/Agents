package MultiThreadding.Wait;

public class Chef extends Thread{
    Restraunt restraunt;

    public Chef(Restraunt restraunt){
        this.restraunt= restraunt;
    }

    
    @Override
    public void run() {
        restraunt.supplyItem();
    }
    
}
