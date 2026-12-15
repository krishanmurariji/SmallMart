using Microsoft.EntityFrameworkCore;

namespace SmallMart.Api.Data;

/// <summary>Tells whether the database answers, for <c>/health</c>. Gives up within about 10 seconds.</summary>
public static class DatabaseProbe
{
    private static readonly TimeSpan ConnectTimeout = TimeSpan.FromSeconds(5);
    private const int QueryTimeoutSeconds = 3;

    public static async Task<bool> AnswersAsync(AppDbContext db, ILogger logger, CancellationToken ct)
    {
        try
        {
            // A cancellation token stops a connection attempt that hangs, but not a query on a server that stopped
            // answering: Npgsql then waits for the server. The query's own timeout does make Npgsql give up.
            using (var connecting = CancellationTokenSource.CreateLinkedTokenSource(ct))
            {
                connecting.CancelAfter(ConnectTimeout);
                await db.Database.OpenConnectionAsync(connecting.Token);
            }
            db.Database.SetCommandTimeout(QueryTimeoutSeconds);
            await db.Database.ExecuteSqlRawAsync("SELECT 1", ct);
            return true;
        }
        catch (Exception ex) when (!ct.IsCancellationRequested)
        {
            logger.LogWarning("Health check: the database did not answer ({Error}).", ex.Message);
            return false;
        }
    }
}

/// <summary>Whether the database setup (migrations, roles, first admin) has finished since the API started.</summary>
public class DatabaseSetupState
{
    private volatile bool _done;

    public bool Done => _done;

    public void MarkDone() => _done = true;
}

/// <summary>
/// Runs the database setup again, in the background, when it failed at startup: for example because a free database
/// was paused for being idle, or the network to it was down. Without this the API would refuse to start at all, and
/// the host would only show "500.30 app failed to start". With it the API starts, <c>/health</c> answers 503 and says
/// the database is unreachable, and everything works again within a few minutes of the database coming back.
/// </summary>
public class DatabaseSetupRetry(
    DatabaseSetupState state, IServiceProvider services, IConfiguration config, TimeProvider clock, ILogger<DatabaseSetupRetry> logger)
    : BackgroundService
{
    private static readonly TimeSpan FirstWait = TimeSpan.FromSeconds(15);
    private static readonly TimeSpan LongestWait = TimeSpan.FromMinutes(5);

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        var wait = FirstWait;
        while (!state.Done)
        {
            await Task.Delay(wait, clock, stoppingToken);
            try
            {
                await DbSeeder.InitialiseAsync(services, config);
                state.MarkDone();
                logger.LogInformation("The database answers again: setup finished.");
            }
            catch (Exception ex) when (ex is not OperationCanceledException)
            {
                wait = wait * 2 > LongestWait ? LongestWait : wait * 2;
                logger.LogError(ex, "Database setup failed again. Next try in {Wait}.", wait);
            }
        }
    }
}
