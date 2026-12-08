"use client";

import { Component, type ReactNode } from "react";

// Renders nothing if a remote asset fails to load, instead of crashing the page
export default class OptionalAsset extends Component<
  { children: ReactNode },
  { failed: boolean }
> {
  state = { failed: false };

  static getDerivedStateFromError() {
    return { failed: true };
  }

  render() {
    return this.state.failed ? null : this.props.children;
  }
}
