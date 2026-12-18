  // A directly opened Advanced Find tab can load the ribbon library in
  // contentIFrame0 without ever evaluating the EnableRule. Start on library
  // load only for that shell. Seeded copies are started by their owner.
  try {
    var shell = X.rootOf(loaderWindow);
    if (!loaderWindow[X.SEED_KEY] && !shell[X.STATE_KEY] && !shell.opener &&
        /\/main\.aspx$/i.test(shell.location.pathname) &&
        /[?&]pagetype=advancedfind(?:&|$)/i.test(shell.location.search)) {
      publicApi.Ribbon.enable();
    }
  } catch (e) {
    X.warn('direct-advanced-find-failed', e);
  }
})(bnz.XsltPatch, window);
