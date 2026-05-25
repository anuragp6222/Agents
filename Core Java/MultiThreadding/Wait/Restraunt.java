package MultiThreadding.Wait;

public class Restraunt {
    boolean isAvailable = false;
    synchronized void order(){
        if(!isAvailable){
            System.out.println("Not Available");
            try{
                wait();//Work only on synchronized block/method
            }catch(Exception e){
                System.out.println(e.getStackTrace());
            }
            
        }
        System.out.println("Order Delivered...");
    }

    synchronized void supplyItem(){
        isAvailable = true;
        System.out.println("Item Available");
        notify();
    }
}
