#! Package specLangSpectate:util
#! Shared pure telemetry math and rolling history buffer helpers.

## Stateless helpers for elapsed deltas, throughput rates, CPU percentages, and bounded histories.
Class is MetricMath{
	replace [String] is namespace: ['specLangSpectate', 'util'];

	merge [[String]] is using: [
		['base', 'struct', Array]
	];

	## Returns positive elapsed milliseconds between [prevMs] and [nowMs], or `0` when unprimed/non-increasing.
	held Function of Int is elapsedMs(Int is prevMs, Int is nowMs){
		if { prevMs > 0 && nowMs > prevMs } then { return nowMs - prevMs; }
		return 0;
	}

	## Computes throughput in tenths of MB/s for [deltaBytes] over [elapsedMs].
	held Function of Int is byteRateTenths(Int is deltaBytes, Int is elapsedMs){
		if { deltaBytes <= 0 || elapsedMs <= 0 } then { return 0; }
		return (deltaBytes * 10000) / (elapsedMs * 1048576);
	}

	## Computes throughput in MB/s (`Float`) for [deltaBytes] over [elapsedMs].
	held Function of Float is byteRateMb(Int is deltaBytes, Int is elapsedMs){
		if { deltaBytes <= 0 || elapsedMs <= 0 } then { return 0.0; }
		return ((deltaBytes as Float) / 1048576.0) / ((elapsedMs as Float) / 1000.0);
	}

	## Computes CPU utilization in tenths of a percent, clamped to `0..1000`.
	held Function of Int is cpuPctTenths(Int is deltaCpuUs, Int is elapsedMs, Int is coreCount){
		if { deltaCpuUs <= 0 || elapsedMs <= 0 } then { return 0; }
		local Int is cores: if { coreCount > 0 } then { coreCount } else { 1 };
		local Int is tenths: deltaCpuUs / (elapsedMs * cores);
		if { tenths > 1000 } then { return 1000; }
		return tenths;
	}

	## Computes bounded history sample count for [windowSec] and [refreshMs].
	held Function of Int is sampleCap(Int is windowSec, Int is refreshMs, Int is minCap: 5, Int is maxCap: 300){
		local Int is safeMs: if { refreshMs > 0 } then { refreshMs } else { 1000 };
		local Int is cap: (windowSec * 1000) / safeMs;
		if { cap < minCap } then { return minCap; }
		if { cap > maxCap } then { return maxCap; }
		return cap;
	}

	## Drops oldest entries from [arr] until its length is at most [cap].
	held Function is trimFloatHist(Array of Float is arr, Int is cap){
		while { arr:length() > cap } {
			arr:removeAt(index: 0);
		}
	}

	## Drops oldest entries from [arr] until its length is at most [cap].
	held Function is trimIntHist(Array of Int is arr, Int is cap){
		while { arr:length() > cap } {
			arr:removeAt(index: 0);
		}
	}

	## Returns an immutable `[Float]` copy of [src] (optionally divided by [divisor]).
	held Function of [Float] is copyFloatHist(Array of Float is src, Float is divisor: 1.0){
		local [Float] is out: [];
		local Boolean is scale: divisor != 1.0 && divisor != 0.0;
		times src:length() { (Int is i)
			local Float is v: src:get(index: i, default: 0.0);
			out:push(item: if { scale } then { v / divisor } else { v });
		}
		return out;
	}

	## Returns the maximum value in [arr] or [floorVal], whichever is larger.
	held Function of Float is maxIn(Array of Float is arr, Float is floorVal){
		local Float is m: floorVal;
		times arr:length() { (Int is i)
			local Float is v: arr:get(index: i, default: 0.0);
			if { v > m } then { m: v; }
		}
		return m;
	}
}
