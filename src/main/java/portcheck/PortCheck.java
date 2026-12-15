package portcheck;

import java.io.IOException;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.util.Locale;

/** Checks connectivity to one TCP host and port. */
public final class PortCheck {
    private static final int DEFAULT_TIMEOUT_MS = 3000;
    private static final int MAX_TIMEOUT_MS = 60000;

    private PortCheck() {
    }

    private static void printUsage() {
        System.err.println("Usage: PortCheck <host> <port> [timeout-ms]");
    }

    static int run(String[] args) {
        if (args.length == 1 && (args[0].equals("--help") || args[0].equals("-h"))) {
            printUsage();
            return 0;
        }
        if (args.length < 2 || args.length > 3) {
            printUsage();
            return 2;
        }

        String host = args[0].trim();
        if (host.isEmpty()) {
            System.err.println("PortCheck: host must not be empty.");
            return 2;
        }

        final int port;
        final int timeoutMs;
        try {
            port = Integer.parseInt(args[1]);
            timeoutMs = args.length == 3 ? Integer.parseInt(args[2]) : DEFAULT_TIMEOUT_MS;
        } catch (NumberFormatException exception) {
            System.err.println("PortCheck: port and timeout must be integers.");
            return 2;
        }

        if (port < 1 || port > 65535) {
            System.err.println("PortCheck: port must be between 1 and 65535.");
            return 2;
        }
        if (timeoutMs < 1 || timeoutMs > MAX_TIMEOUT_MS) {
            System.err.println("PortCheck: timeout must be between 1 and 60000 milliseconds.");
            return 2;
        }

        try (Socket socket = new Socket()) {
            socket.connect(new InetSocketAddress(host, port), timeoutMs);
            System.out.printf(Locale.ROOT, "CONNECTED %s:%d (%d ms timeout)%n", host, port, timeoutMs);
            return 0;
        } catch (IOException exception) {
            System.err.printf(Locale.ROOT, "NOT CONNECTED %s:%d — %s%n", host, port, exception.getMessage());
            return 1;
        }
    }

    public static void main(String[] args) {
        int result = run(args);
        if (result != 0) {
            System.exit(result);
        }
    }
}
