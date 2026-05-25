package MultiThreadding;

public class CustomThread extends Thread{

    @Override
    public void run() {
        System.out.println("Thread running: " + Thread.currentThread().getName());
    }
    
}
