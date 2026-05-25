package MultiThreadding.Syncronization;

public class BankAccount {
    int balance = 1000;
    void withdraw(int amount){
        /*

        if (balance > amount) {
           System.out.println("Withdrawing amount");
           balance -= amount; 
        }else{
            System.out.println("Insufficient Balance");
        }

        We have to use Synchronized Keyword either at method level or block level
        public synchronized void withdraw(int amount){....} -> but at method level whole code is accessed by only one thread..which sometime not required

         */
 
        //This ensure only one Thread can enter into this block  -> Still can't guarantee which goes first but whichever enter execute full code and then exit
    
        synchronized(this){

            if (balance > amount) {
           System.out.println("Withdrawing amount");
           balance -= amount; 
        }else{
            System.out.println("Insufficient Balance");
        }
        }
    }
}
