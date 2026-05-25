package MultiThreadding.Syncronization;

public class ConsumerDemo extends Thread{
    BankAccount bankAccount;

    public ConsumerDemo(BankAccount bankAccount){

        this.bankAccount = bankAccount;
    }
    
    
    @Override
    public void run() {
        bankAccount.withdraw(800);
    }

    
}
