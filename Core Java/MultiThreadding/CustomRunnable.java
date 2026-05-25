package MultiThreadding;

public class CustomRunnable implements Runnable{

    @Override
    public void run() {
        System.out.println("Runnable Running: "+ Thread.currentThread().getName());
    }
    
}
