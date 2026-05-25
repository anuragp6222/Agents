package MultiThreadding;

public class App {
    public static void main(String[] args) {
        CustomThread thread = new CustomThread();
        thread.start(); //Don't call run directly

        
        Thread thread2 = new Thread(new CustomRunnable());
        thread2.start();

        // Using lambda expression
        Thread lThread = new Thread(() -> {
            System.out.println("Lambda Thread is running");
        });


        //Runnable Using lambda expression
        Runnable r1 = new Runnable() {
            @Override
            public void run(){
                System.out.println("THread using runnable");
            }

        };
        Thread rThread = new Thread(r1);
        rThread.start();

        lThread.start();
        //Thread Naming (For Debugging)
        lThread.setName("Worker Thread 1");
        //Daemon Thread(A daemon thread runs in the background and does not prevent the JVM from exiting.)
        lThread.setDaemon(true);

        lThread.setPriority(Thread.MAX_PRIORITY);

        long threadId = thread.getId();

        Thread.State state = thread.getState();
        
    }
}
